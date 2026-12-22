
from schemas.mapping import MappingResult
from schemas.target_schema import TargetSchema


class MappingQualityService:

    @staticmethod
    def analyze(
        mapping_result: MappingResult,
        target_schema: TargetSchema,
        confidence_threshold: float = 0.70,
    ) -> dict:

        issues = []
        mapped_entities = set()

        required_fields_missing = []
        low_confidence_mappings = []
        review_mappings = []
        unmapped_columns = []

        # Build target entity lookup.
        entity_lookup = {
            entity.entity_type: entity
            for entity in target_schema.entities
        }

        # Analyze each entity mapping.
        for entity_mapping in mapping_result.entity_mappings:

            entity_type = entity_mapping.target_entity
            target_entity = entity_lookup.get(entity_type)

            if target_entity is None:
                issues.append(
                    f"Unknown target entity: {entity_type}"
                )
                continue

            mapped_entities.add(entity_type)

            # Track target fields that have reliable mappings.
            reliably_mapped_fields = set()

            for field_mapping in entity_mapping.field_mappings:

                target_field = field_mapping.target_field

                if field_mapping.status == "unmapped":
                    unmapped_columns.append(
                        field_mapping.source_column.model_dump()
                    )
                    continue

                if field_mapping.status == "needs_review":
                    review_mappings.append({
                        "entity": entity_type,
                        "field": target_field,
                        "source_column": (
                            field_mapping.source_column.column_name
                        ),
                        "confidence": field_mapping.confidence,
                    })

                if field_mapping.confidence < confidence_threshold:
                    low_confidence_mappings.append({
                        "entity": entity_type,
                        "field": target_field,
                        "source_column": (
                            field_mapping.source_column.column_name
                        ),
                        "confidence": field_mapping.confidence,
                    })

                if (
                    field_mapping.status == "mapped"
                    and field_mapping.confidence >= confidence_threshold
                ):
                    reliably_mapped_fields.add(target_field)

            # Include explicitly listed unmapped columns.
            for column in entity_mapping.unmapped_columns:
                unmapped_columns.append(column.model_dump())

            # Check required target fields.
            for field in target_entity.fields:

                if (
                    field.required
                    and field.name not in reliably_mapped_fields
                    and field.default_value is None
                ):
                    required_fields_missing.append({
                        "entity": entity_type,
                        "field": field.name,
                    })

       
        # Identify source columns mapped successfully
        # across all target entities.
        mapped_source_columns = {
            (
                field_mapping.source_column.sheet_name,
                field_mapping.source_column.column_id,
            )
            for entity_mapping in mapping_result.entity_mappings
            for field_mapping in entity_mapping.field_mappings
            if field_mapping.status == "mapped"
        }

        # Remove columns that are mapped in another entity.
        unique_unmapped = {}

        for column in unmapped_columns:
            key = (
                column.get("sheet_name"),
                column.get("column_id"),
            )

            if key not in mapped_source_columns:
                unique_unmapped[key] = column

        unmapped_columns = list(unique_unmapped.values())


        # Check relationships when both related entities are mapped.
        missing_relationships = []

        existing_relationships = {
            (relationship.parent_entity, relationship.child_entity)
            for relationship in mapping_result.relationship_mappings
        }

        for relationship in target_schema.relationships:

            parent = relationship.parent_entity
            child = relationship.child_entity

            if parent in mapped_entities and child in mapped_entities:
                if (parent, child) not in existing_relationships:
                    missing_relationships.append({
                        "parent_entity": parent,
                        "child_entity": child,
                    })

        # Generate quality issues.
        if required_fields_missing:
            issues.append("Some required target fields are missing.")

        if low_confidence_mappings:
            issues.append("Some mappings have low confidence.")

        if review_mappings:
            issues.append("Some mappings require human review.")

        if unmapped_columns:
            issues.append("Some source columns are unmapped.")

        if missing_relationships:
            issues.append("Some entity relationships are not mapped.")

        total_mappings = sum(
            len(entity_mapping.field_mappings)
            for entity_mapping in mapping_result.entity_mappings
        )

        
        # Calculate required-field coverage.
        total_required_fields = sum(
            1
            for entity_mapping in mapping_result.entity_mappings
            if entity_mapping.target_entity in entity_lookup
            for field in entity_lookup[
                entity_mapping.target_entity
            ].fields
            if field.required and field.default_value is None
        )

        mapped_required_fields = (
            total_required_fields - len(required_fields_missing)
        )

        required_coverage = (
            mapped_required_fields / total_required_fields
            if total_required_fields > 0
            else 1.0
        )

        # Calculate average confidence.
        valid_mappings = [
            field_mapping
            for entity_mapping in mapping_result.entity_mappings
            for field_mapping in entity_mapping.field_mappings
            if field_mapping.status != "unmapped"
        ]

        average_confidence = (
            sum(item.confidence for item in valid_mappings)
            / len(valid_mappings)
            if valid_mappings
            else 0.0
        )

        # Calculate mapping status ratio.
        total_mappings = sum(
            len(entity_mapping.field_mappings)
            for entity_mapping in mapping_result.entity_mappings
        )

        mapped_count = sum(
            1
            for entity_mapping in mapping_result.entity_mappings
            for item in entity_mapping.field_mappings
            if item.status == "mapped"
        )

        mapping_status_ratio = (
            mapped_count / total_mappings
            if total_mappings > 0
            else 0.0
        )

        # Calculate relationship coverage.
        expected_relationships = [
            relationship
            for relationship in target_schema.relationships
            if (
                relationship.parent_entity in mapped_entities
                and relationship.child_entity in mapped_entities
            )
        ]

        relationship_coverage = (
            (
                len(expected_relationships)
                - len(missing_relationships)
            ) / len(expected_relationships)
            if expected_relationships
            else 1.0
        )

        # Weighted quality score.
        quality_score = round(
            (
                required_coverage * 40
                + average_confidence * 30
                + mapping_status_ratio * 20
                + relationship_coverage * 10
            ),
            2,
        )


        # Generate actionable recommendations.
        recommendations = []

        # 1. Missing required fields.
        for item in required_fields_missing:
            recommendations.append({
                "type": "missing_required_field",
                "entity": item["entity"],
                "field": item["field"],
                "message": (
                    f"Required field '{item['field']}' "
                    f"is missing from {item['entity']}."
                ),
                "action": (
                    "Map a source column to this field, "
                    "or provide a valid default value."
                ),
            })

        # 2. Low-confidence mappings.
        for item in low_confidence_mappings:
            recommendations.append({
                "type": "low_confidence",
                "entity": item["entity"],
                "field": item["field"],
                "message": (
                    f"Mapping '{item['source_column']}' to "
                    f"'{item['field']}' has low confidence "
                    f"({item['confidence']:.2f})."
                ),
                "action": (
                    "Review the source column and confirm "
                    "whether the suggested target field is correct."
                ),
            })

        # 3. Human review required.
        for item in review_mappings:
            recommendations.append({
                "type": "needs_review",
                "entity": item["entity"],
                "field": item["field"],
                "message": (
                    f"Mapping '{item['source_column']}' "
                    f"requires human review."
                ),
                "action": (
                    "Confirm or correct this mapping before import."
                ),
            })

        # 4. Unmapped source columns.
        for column in unmapped_columns:
            recommendations.append({
                "type": "unmapped_column",
                "entity": None,
                "field": None,
                "message": (
                    f"Source column '{column['column_name']}' "
                    f"has not been mapped."
                ),
                "action": (
                    "Map this column to a suitable target field "
                    "or explicitly exclude it from the import."
                ),
            })

        # 5. Missing entity relationships.
        for relationship in missing_relationships:
            recommendations.append({
                "type": "missing_relationship",
                "entity": relationship["child_entity"],
                "field": relationship["child_entity"],
                "message": (
                    f"Relationship between "
                    f"'{relationship['parent_entity']}' and "
                    f"'{relationship['child_entity']}' is missing."
                ),
                "action": (
                    "Identify the source columns connecting "
                    "the parent and child records."
                ),
            })


        return {
            "quality_score": quality_score,
            "is_complete": (
                not required_fields_missing
                and not low_confidence_mappings
                and not review_mappings
                and not unmapped_columns
                and not missing_relationships
            ),
            "total_mappings": total_mappings,
            "required_fields_missing": required_fields_missing,
            "low_confidence_mappings": low_confidence_mappings,
            "review_mappings": review_mappings,
            "unmapped_columns": unmapped_columns,
            "missing_relationships": missing_relationships,
            "issues": issues,
            "recommendations": recommendations,
        }

