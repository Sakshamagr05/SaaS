
from schemas.mapping import (
    MappingResult,
    EntityMapping,
    FieldMapping,
    SourceColumnRef,
    LookupRequirement,
)
from services.mapping_validation_service import MappingValidationService
from services.schema_provider import SchemaProvider


target_schema = SchemaProvider.get_procurement_schema()

file_profile = {
    "sheet_name": None,
    "columns": [
        {
            "column_id": "column_0",
            "column_name": "PO Number",
            "column_position": 0,
        },
        {
            "column_id": "column_1",
            "column_name": "Supplier Name",
            "column_position": 1,
        },
    ],
}


def create_mapping(
    source_column_id="column_1",
    source_column_name="Supplier Name",
    target_field="supplier_id",
    lookup=None,
):
    return MappingResult(
        entity_mappings=[
            EntityMapping(
                target_entity="purchase_order",
                field_mappings=[
                    FieldMapping(
                        source_column=SourceColumnRef(
                            sheet_name=None,
                            column_id=source_column_id,
                            column_name=source_column_name,
                            column_position=1,
                        ),
                        target_entity="purchase_order",
                        target_field=target_field,
                        confidence=0.95,
                        reasoning="Test mapping",
                        status="mapped",
                        lookup=lookup,
                    )
                ],
            )
        ]
    )


def run_test(name, mapping, should_pass):
    errors = MappingValidationService.validate_all(
        mapping,
        target_schema,
        file_profile,
    )

    passed = len(errors) == 0

    if passed == should_pass:
        print(f"{name}: PASSED")
    else:
        print(f"{name}: FAILED")
        print("Errors:", errors)


# 1. Valid source and target mapping
valid_lookup = LookupRequirement(
    lookup_entity="supplier",
    lookup_field="supplier_name",
    lookup_return_field="id",
)

run_test(
    "Valid complete mapping",
    create_mapping(lookup=valid_lookup),
    True,
)


# 2. Invalid target field
run_test(
    "Invalid target field",
    create_mapping(
        target_field="random_field",
        lookup=None,
    ),
    False,
)


# 3. Invalid source column
run_test(
    "Invalid source column",
    create_mapping(
        source_column_id="column_99",
        source_column_name="Unknown Column",
        lookup=valid_lookup,
    ),
    False,
)


# 4. Missing foreign-key lookup
run_test(
    "Missing foreign-key lookup",
    create_mapping(lookup=None),
    False,
)
