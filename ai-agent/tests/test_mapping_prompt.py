
from prompts.mapping_prompt import MappingPrompt
from services.schema_provider import SchemaProvider


def test_mapping_prompt():

    target_schema = SchemaProvider.get_procurement_schema()

    file_profile = {
        "file_name": "purchase_orders.xlsx",
        "sheet_name": "Purchase Orders",
        "total_rows": 3,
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

    prompt = MappingPrompt.build_prompt(
        file_profile=file_profile,
        target_schema=target_schema,
    )

    required_content = [
        "SOURCE FILE INFORMATION",
        "AVAILABLE TARGET SCHEMA",
        "EXACT FOREIGN-KEY LOOKUP RULES",
        "MULTI-SHEET MAPPING RULES",
        "RELATIONSHIP MAPPING RULES",
        "PO Number",
        "Supplier Name",
        "purchase_order",
        "supplier_id",
        "column_0",
        "column_1",
        "structured output schema",
    ]

    for item in required_content:
        assert item in prompt, f"Missing prompt content: {item}"
        print(f"{item}: PASSED")

    # Verify foreign-key metadata directly from the schema.
    foreign_key_rules = MappingPrompt._build_foreign_key_rules(
        target_schema
    )

    assert "supplier" in foreign_key_rules
    assert "supplier_name" in foreign_key_rules
    assert "supplier_id" in foreign_key_rules
    assert "purchase_order" in foreign_key_rules

    print("Supplier foreign-key metadata: PASSED")

    print("\nPrompt length:", len(prompt), "characters")


if __name__ == "__main__":
    test_mapping_prompt()
