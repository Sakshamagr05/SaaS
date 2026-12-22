
import json

from schemas.target_schema import TargetSchema


class MappingPrompt:

    @staticmethod
    def _build_foreign_key_rules(target_schema: TargetSchema) -> str:
        """
        Extract foreign-key lookup instructions dynamically
        from the target schema.
        """

        foreign_keys = []

        for entity in target_schema.entities:
            for field in entity.fields:
                if field.is_foreign_key:
                    foreign_keys.append({
                        "target_entity": entity.entity_type,
                        "target_field": field.name,
                        "lookup_entity": field.related_entity,
                        "lookup_field": field.lookup_field,
                        "lookup_return_field": field.lookup_return_field,
                    })

        if not foreign_keys:
            return "No foreign-key fields are defined in the target schema."

        return json.dumps(foreign_keys, indent=2, default=str)

    @staticmethod
    def build_prompt(
        file_profile: dict,
        target_schema: TargetSchema,
        previous_mapping: dict | None = None,
        validation_errors: list[str] | None = None,
        mapping_suggestions: list[dict] | None = None,
    ) -> str:

        source_data = json.dumps(
            file_profile,
            indent=2,
            default=str,
        )

        target_data = json.dumps(
            target_schema.model_dump(),
            indent=2,
            default=str,
        )

        foreign_key_data = MappingPrompt._build_foreign_key_rules(
            target_schema
        )

        previous_mapping_data = (
            json.dumps(previous_mapping, indent=2, default=str)
            if previous_mapping
            else "No previous mapping available."
        )

        validation_error_data = json.dumps(
            validation_errors or [],
            indent=2,
            default=str,
        )

        mapping_suggestions_data = json.dumps(
            mapping_suggestions or [],
            indent=2,
            default=str,
        )

        return f"""
You are an expert AI data-mapping assistant for a manufacturing
procurement SaaS application.

Your task is to analyze uploaded spreadsheet data and suggest
mappings between source columns and target database fields.

You must follow all the instructions below.

## 1. SOURCE FILE INFORMATION

The uploaded file has been profiled.

Here is its profile:

{source_data}

Rules:
- Use only the source columns provided in this profile.
- Every source column has a unique column_id.
- Never identify a source column using its name alone.
- Preserve sheet_name, column_id, column_name, and column_position.
- Duplicate column names must be treated as separate columns.
- Use sample values and data types to understand column meaning.

## 2. AVAILABLE TARGET SCHEMA

These are the target entities and fields available for mapping:

{target_data}

Rules:
- Use only entities present in this schema.
- Use only fields belonging to the selected target entity.
- Do not invent target entities or target fields.
- Do not map generated fields such as IDs or timestamps unless
  explicitly included in the target schema.
- The target_entity in every field mapping must match the
  target entity of its enclosing EntityMapping.

## 3. FIELD MAPPING RULES

For every source column:

1. Identify its likely meaning using its name, data type,
   sample values, and available context.

2. Find the most appropriate target field.

3. Assign a confidence score between 0.0 and 1.0.

4. Provide a short explanation for your decision.

5. Set the mapping status:
   - mapped: clear and reliable mapping.
   - needs_review: possible mapping, but human confirmation is needed.
   - unmapped: no suitable target field exists.

6. If a column is unmapped:
   - Set target_field to null.
   - Do not provide a lookup requirement.

7. If a mapping is uncertain, do not pretend it is certain.
   Use needs_review or unmapped as appropriate.

8. Do not force a source column into a target field just because
   their names look similar.

## 4. EXACT FOREIGN-KEY LOOKUP RULES

The following foreign-key lookup definitions have been extracted
directly from the target schema:

{foreign_key_data}

These definitions are authoritative.

For every foreign-key mapping:

1. Match the target entity and target field to the exact
   definition listed above.

2. Set lookup_entity to the exact related entity.

3. Set lookup_field to the exact lookup field.

4. Set lookup_return_field to the exact return field.

5. Never replace these values with guessed names or synonyms.

6. Never generate database IDs yourself. The lookup process
   will resolve the human-readable value to the database ID.

7. Do not use a lookup field that is not defined in the schema.

8. If the source data does not provide enough information
   to identify a reliable lookup value, do not fabricate one.
   Mark the source column as unmapped if the required lookup
   metadata cannot be supplied reliably.

Example:

If the schema defines:

- target_entity: purchase_order
- target_field: supplier_id
- lookup_entity: supplier
- lookup_field: supplier_name
- lookup_return_field: id

Then the mapping must use exactly:

- target_entity: purchase_order
- target_field: supplier_id
- lookup_entity: supplier
- lookup_field: supplier_name
- lookup_return_field: id

Do not substitute vendor.name, supplier.name, or any other
field unless that exact field is defined in the schema.

## 5. MULTI-SHEET MAPPING RULES

If the source file contains multiple sheets:

- Preserve the original sheet name for every source column.
- Map each sheet to the appropriate target entity.
- Do not assume every sheet represents a separate entity.
- Use the available entity relationships to understand
  parent-child structures.
- Do not combine unrelated sheets without evidence.

## 6. RELATIONSHIP MAPPING RULES

If the source file contains related parent and child records:

- Identify possible parent-child relationships.
- Use only relationships defined in the target schema.
- Identify the source columns that connect the records.
- Use the exact parent_entity, child_entity, parent_key,
  and child_key defined by the schema.
- Do not invent relationships.
- If a relationship cannot be established confidently,
  do not fabricate a relationship mapping.

## 7. IMPORTANT RESTRICTIONS

- Never invent source columns.
- Never invent target entities or fields.
- Never invent database IDs.
- Never modify original source column identities.
- Never assume that two columns with the same name are identical.
- Never invent foreign-key lookup metadata.
- Do not make unsupported assumptions about missing data.
- Prefer accuracy over forcing a mapping.

## 8. OUTPUT REQUIREMENTS

Return the result using the required structured output schema.

The result must contain:
- entity_mappings
- relationship_mappings
- notes

Every entity mapping must include:
- source_sheet_name
- target_entity
- field_mappings
- unmapped_columns

Every field mapping must include:
- source_column
- target_entity
- target_field
- confidence
- reasoning
- status
- lookup when applicable

Additional requirements:

- Every field mapping's target_entity must match its enclosing
  EntityMapping target_entity.
- An unmapped field must have target_field set to null.
- An unmapped field must not contain lookup metadata.
- A foreign-key mapping must use the exact lookup metadata
  extracted from the target schema.
- Do not omit required properties from the structured output.
- Return only information supported by the source profile
  and target schema.

## 9. APPROVED MAPPING MEMORY

The following mappings were previously approved by the user
for this account:

{mapping_suggestions_data}

Rules:

1. Treat these mappings as historical suggestions, not guaranteed
   correct mappings.
2. Prefer a previous mapping when the source column, target entity,
   and target field are compatible with the current data.
3. Verify every suggested mapping against the current source profile
   and available target schema.
4. Never reuse a mapping if its target entity or field is unavailable.
5. Never copy foreign-key lookup metadata unless it exactly matches
   the current target schema.
6. Do not force a mapping based only on a similar column name.
7. If memory conflicts with current source data, prioritize the
   current source data.
8. Memory suggestions must not override validation errors or
   correction instructions.
9. Use historical confidence as supporting evidence, not as the
   final confidence score.
10. If no useful memory exists, generate mappings normally.  

## 10. CORRECTION AND RETRY INSTRUCTIONS

Previous mapping:

{previous_mapping_data}

Validation errors:

{validation_error_data}

If a previous mapping and validation errors are provided:

1. Analyze every validation error carefully.
2. Correct the previous mapping to resolve those errors.
3. Preserve source column identities.
4. Do not change valid mappings unnecessarily.
5. Do not invent source columns, target fields, relationships,
   lookup metadata, or database IDs.
6. Return a complete corrected MappingResult.
7. If an error cannot be resolved using available information,
   mark the relevant source column as unmapped or needs_review
   without fabricating lookup metadata.
8. Ensure the corrected result follows every target-schema rule.

Return only the structured result.
"""
