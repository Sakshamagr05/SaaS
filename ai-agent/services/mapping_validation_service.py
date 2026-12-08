
from schemas.mapping import MappingResult
from schemas.target_schema import TargetSchema


class MappingValidationService:

    @staticmethod
    def validate_mapping(
        mapping_result: MappingResult,
        target_schema: TargetSchema
    ) -> list[str]:

        errors = []

        # Create an entity lookup for quick validation.
        entity_lookup = {
            entity.entity_type: entity
            for entity in target_schema.entities
        }

        for entity_mapping in mapping_result.entity_mappings:

            target_entity = entity_lookup.get(
                entity_mapping.target_entity
            )

            if target_entity is None:
                errors.append(
                    f"Invalid target entity: "
                    f"{entity_mapping.target_entity}"
                )
                continue

            # Get valid field names for this entity.
            valid_fields = {
                field.name: field
                for field in target_entity.fields
            }

            for field_mapping in entity_mapping.field_mappings:

                if field_mapping.target_field is None:
                    continue

                target_field = valid_fields.get(
                    field_mapping.target_field
                )

                if target_field is None:
                    errors.append(
                        f"Invalid target field "
                        f"'{field_mapping.target_field}' "
                        f"for entity "
                        f"'{entity_mapping.target_entity}'"
                    )
                    continue

                # Validate foreign-key lookup requirements.
                if target_field.is_foreign_key:

                    if field_mapping.lookup is None:
                        errors.append(
                            f"Missing lookup requirement for "
                            f"foreign key "
                            f"'{target_field.name}'"
                        )
                        continue

                    if (
                        field_mapping.lookup.lookup_entity
                        != target_field.related_entity
                    ):
                        errors.append(
                            f"Incorrect lookup entity for "
                            f"'{target_field.name}'. "
                            f"Expected "
                            f"'{target_field.related_entity}'"
                        )

                    if (
                        field_mapping.lookup.lookup_field
                        != target_field.lookup_field
                    ):
                        errors.append(
                            f"Incorrect lookup field for "
                            f"'{target_field.name}'. "
                            f"Expected "
                            f"'{target_field.lookup_field}'"
                        )

                    if (
                        field_mapping.lookup.lookup_return_field
                        != target_field.lookup_return_field
                    ):
                        errors.append(
                            f"Incorrect lookup return field for "
                            f"'{target_field.name}'. "
                            f"Expected "
                            f"'{target_field.lookup_return_field}'"
                        )

                elif field_mapping.lookup is not None:
                    errors.append(
                        f"Unexpected lookup requirement for "
                        f"non-foreign-key field "
                        f"'{target_field.name}'"
                    )

        return errors


    @staticmethod
    def validate_source_columns(
        mapping_result: MappingResult,
        file_profile: dict,
    ) -> list[str]:

        errors = []

        # Collect valid source columns from all sheets.
        valid_columns = {}

        for sheet in file_profile.get("sheets", []):
            sheet_name = sheet.get("sheet_name")

            for column in sheet.get("columns", []):
                column_id = column.get("column_id")

                valid_columns[(sheet_name, column_id)] = column

        # Support a single-sheet profile without a "sheets" key.
        if not valid_columns:
            sheet_name = file_profile.get("sheet_name")

            for column in file_profile.get("columns", []):
                column_id = column.get("column_id")

                valid_columns[(sheet_name, column_id)] = column

        # Validate every mapped source column.
        for entity_mapping in mapping_result.entity_mappings:

            for field_mapping in entity_mapping.field_mappings:
                source = field_mapping.source_column

                key = (source.sheet_name, source.column_id)

                actual_column = valid_columns.get(key)

                if actual_column is None:
                    errors.append(
                        f"Unknown source column: "
                        f"'{source.column_name}' "
                        f"(ID: {source.column_id}, "
                        f"Sheet: {source.sheet_name})"
                    )
                    continue

                if (
                    actual_column.get("column_position")
                    != source.column_position
                ):
                    errors.append(
                        f"Incorrect column position for "
                        f"'{source.column_name}'"
                    )

                if (
                    actual_column.get("column_name")
                    != source.column_name
                ):
                    errors.append(
                        f"Source column name mismatch for "
                        f"'{source.column_id}'. "
                        f"Expected "
                        f"'{actual_column.get('column_name')}'"
                    )

        return errors


    @staticmethod
    def validate_all(
        mapping_result: MappingResult,
        target_schema: TargetSchema,
        file_profile: dict,
    ) -> list[str]:

        errors = []

        # Validate target entities, fields, and lookups.
        target_errors = MappingValidationService.validate_mapping(
            mapping_result,
            target_schema,
        )

        errors.extend(target_errors)

        # Validate source columns.
        source_errors = MappingValidationService.validate_source_columns(
            mapping_result,
            file_profile,
        )

        errors.extend(source_errors)

        return errors

