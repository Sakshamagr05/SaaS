
from schemas.mapping import (
    MappingResult,
    EntityMapping,
    FieldMapping,
    SourceColumnRef,
)
from services.mapping_validation_service import MappingValidationService


# Simulated file profile from the profiling service.
file_profile = {
    "sheet_name": None,
    "columns": [
        {
            "column_id": "column_0",
            "column_name": "Supplier Name",
            "column_position": 0,
        },
        {
            "column_id": "column_1",
            "column_name": "Quantity",
            "column_position": 1,
        },
        {
            "column_id": "column_2",
            "column_name": "Quantity",
            "column_position": 2,
        },
    ],
}


def create_mapping(
    column_id="column_0",
    column_name="Supplier Name",
    column_position=0,
):
    return MappingResult(
        entity_mappings=[
            EntityMapping(
                target_entity="purchase_order",
                field_mappings=[
                    FieldMapping(
                        source_column=SourceColumnRef(
                            sheet_name=None,
                            column_id=column_id,
                            column_name=column_name,
                            column_position=column_position,
                        ),
                        target_entity="purchase_order",
                        target_field="order_number",
                        confidence=0.95,
                        reasoning="Test mapping",
                        status="mapped",
                    )
                ],
            )
        ]
    )


def run_test(name, mapping, should_pass):
    errors = MappingValidationService.validate_source_columns(
        mapping,
        file_profile,
    )

    passed = len(errors) == 0

    if passed == should_pass:
        print(f"{name}: PASSED")
    else:
        print(f"{name}: FAILED")
        print("Errors:", errors)


# 1. Valid source column
run_test(
    "Valid source column",
    create_mapping(),
    True,
)

# 2. Invented source column ID
run_test(
    "Unknown source column",
    create_mapping(
        column_id="column_99",
        column_name="Supplier ID",
        column_position=99,
    ),
    False,
)

# 3. Incorrect source column position
run_test(
    "Incorrect column position",
    create_mapping(
        column_id="column_0",
        column_name="Supplier Name",
        column_position=5,
    ),
    False,
)

# 4. Incorrect source column name
run_test(
    "Incorrect column name",
    create_mapping(
        column_id="column_0",
        column_name="Supplier ID",
        column_position=0,
    ),
    False,
)

# 5. Duplicate column name with correct identity
run_test(
    "Duplicate column name - second column",
    create_mapping(
        column_id="column_2",
        column_name="Quantity",
        column_position=2,
    ),
    True,
)
