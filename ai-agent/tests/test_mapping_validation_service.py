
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


def create_source_column(name="Supplier Name"):
    return SourceColumnRef(
        column_id="column_0",
        column_name=name,
        column_position=0,
    )


def create_mapping(
    entity="purchase_order",
    field="supplier_id",
    lookup=None,
):
    return MappingResult(
        entity_mappings=[
            EntityMapping(
                target_entity=entity,
                field_mappings=[
                    FieldMapping(
                        source_column=create_source_column(),
                        target_entity=entity,
                        target_field=field,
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
    errors = MappingValidationService.validate_mapping(
        mapping,
        target_schema,
    )

    if should_pass:
        assert errors == [], f"{name}: Unexpected errors: {errors}"
    else:
        assert errors, f"{name}: Expected validation errors but got none"


def test_all_mapping_validation_cases():

    # 1. Valid foreign-key mapping
    valid_lookup = LookupRequirement(
        lookup_entity="supplier",
        lookup_field="supplier_name",
        lookup_return_field="id",
    )

    run_test(
        "Valid foreign-key mapping",
        create_mapping(lookup=valid_lookup),
        True,
    )

    # 2. Invalid target entity
    run_test(
        "Invalid target entity",
        create_mapping(
            entity="unknown_entity",
            field="supplier_id",
        ),
        False,
    )

    # 3. Invalid target field
    run_test(
        "Invalid target field",
        create_mapping(field="random_field"),
        False,
    )

    # 4. Missing foreign-key lookup
    run_test(
        "Missing foreign-key lookup",
        create_mapping(lookup=None),
        False,
    )

    # 5. Incorrect lookup entity
    wrong_entity_lookup = LookupRequirement(
        lookup_entity="material",
        lookup_field="supplier_name",
        lookup_return_field="id",
    )

    run_test(
        "Incorrect lookup entity",
        create_mapping(lookup=wrong_entity_lookup),
        False,
    )

    # 6. Incorrect lookup field
    wrong_field_lookup = LookupRequirement(
        lookup_entity="supplier",
        lookup_field="email",
        lookup_return_field="id",
    )

    run_test(
        "Incorrect lookup field",
        create_mapping(lookup=wrong_field_lookup),
        False,
    )

    # 7. Unexpected lookup on a normal field
    unexpected_lookup = LookupRequirement(
        lookup_entity="supplier",
        lookup_field="supplier_name",
        lookup_return_field="id",
    )

    run_test(
        "Unexpected lookup on normal field",
        create_mapping(
            field="order_number",
            lookup=unexpected_lookup,
        ),
        False,
    )

    # 8. Incorrect lookup entity (vendor instead of supplier)
    wrong_vendor_lookup = LookupRequirement(
        lookup_entity="vendor",
        lookup_field="name",
        lookup_return_field="id",
    )

    run_test(
        "Incorrect vendor lookup",
        create_mapping(lookup=wrong_vendor_lookup),
        False,
    )

    # 9. Incorrect lookup return field
    wrong_return_field_lookup = LookupRequirement(
        lookup_entity="supplier",
        lookup_field="supplier_name",
        lookup_return_field="supplier_name",
    )

    run_test(
        "Incorrect lookup return field",
        create_mapping(lookup=wrong_return_field_lookup),
        False,
    )
