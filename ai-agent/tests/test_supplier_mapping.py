
from services.mapping_service import MappingService
from services.schema_provider import SchemaProvider
from services.mapping_validation_service import MappingValidationService


def test_supplier_foreign_key_mapping():

    target_schema = SchemaProvider.get_procurement_schema()

    file_profile = {
        "file_name": "purchase_orders.xlsx",
        "sheet_name": "Purchase Orders",
        "total_rows": 2,
        "total_columns": 2,
        "columns": [
            {
                "column_id": "column_0",
                "column_name": "PO Number",
                "column_position": 0,
                "data_type": "string",
            },
            {
                "column_id": "column_1",
                "column_name": "Supplier Name",
                "column_position": 1,
                "data_type": "string",
            },
        ],
        "sample_rows": [
            {
                "column_0": "PO-001",
                "column_1": "ABC Suppliers",
            },
            {
                "column_0": "PO-002",
                "column_1": "XYZ Traders",
            },
        ],
    }

    print("\nGenerating supplier mapping with Groq...")

    result = MappingService.generate_mapping(
        file_profile=file_profile,
        target_schema=target_schema,
    )

    print("\n========== GENERATED MAPPING ==========")
    print(result.model_dump_json(indent=4))

    # Find the Supplier Name mapping.
    supplier_mapping = next(
        (
            mapping
            for entity_mapping in result.entity_mappings
            for mapping in entity_mapping.field_mappings
            if mapping.source_column.column_name == "Supplier Name"
        ),
        None,
    )

    assert supplier_mapping is not None, "Supplier Name mapping not found"

    assert supplier_mapping.target_entity == "purchase_order"
    assert supplier_mapping.target_field == "supplier_id"
    assert supplier_mapping.lookup is not None

    assert supplier_mapping.lookup.lookup_entity == "supplier"
    assert supplier_mapping.lookup.lookup_field == "supplier_name"
    assert supplier_mapping.lookup.lookup_return_field == "id"

    # Validate the complete mapping against the schema and source profile.
    errors = MappingValidationService.validate_all(
        result,
        target_schema,
        file_profile,
    )

    print("\n========== VALIDATION ERRORS ==========")
    print(errors)

    assert errors == [], f"Mapping validation failed: {errors}"

    print("\nSupplier foreign-key mapping: PASSED")
    print("Supplier lookup metadata: PASSED")
    print("Complete mapping validation: PASSED")


if __name__ == "__main__":
    test_supplier_foreign_key_mapping()
