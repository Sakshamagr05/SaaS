
from services.llm_service import get_llm
from schemas.mapping import MappingResult


def test_structured_mapping():

    llm = get_llm()

    structured_llm = llm.with_structured_output(
        MappingResult,
        method="json_mode"
    )

    prompt = """
    You are a data mapping assistant for ProcureWise.

    Target entity: purchase_order

    Source Excel columns:
    - PO Number
    - Vendor
    - Order Date
    - Qty

    Target database schema:

    Entity: purchase_order
    Fields:
    - order_number
    - supplier_id
    - order_date
    - expected_delivery_date
    - status

    Entity: supplier
    Fields:
    - id
    - supplier_name
    - email
    - phone
    - address

    Foreign key relationship:
    - purchase_order.supplier_id references supplier.id

    Lookup instructions:
    - The source column "Vendor" maps to purchase_order.supplier_id.
    - Use supplier as the lookup entity.
    - Use supplier_name as the lookup field.
    - Use id as the lookup return field.
    - Never invent entity names or lookup fields.

    Instructions:
    1. Map source columns to appropriate target fields.
    2. Do not invent mappings.
    3. If a source column has no reliable match,
       set target_field to null.
    4. Give a confidence score between 0 and 1.
    5. Explain each mapping.
    """

    prompt += f"""

    IMPORTANT:
    Return a valid JSON object only.
    Do not use Markdown code fences.

    Every field mapping MUST contain:
    - source_column
    - target_entity
    - target_field
    - confidence
    - reasoning
    - status

    The target_entity must be explicitly included
    in every FieldMapping object.

    Follow this exact Pydantic schema:

    {MappingResult.model_json_schema()}
    """

    result = structured_llm.invoke(prompt)

    vendor_mapping = next(
    mapping
    for entity_mapping in result.entity_mappings
    for mapping in entity_mapping.field_mappings
    if mapping.source_column.column_name == "Vendor"
)

    assert vendor_mapping.target_entity == "purchase_order"
    assert vendor_mapping.target_field == "supplier_id"
    assert vendor_mapping.lookup.lookup_entity == "supplier"
    assert vendor_mapping.lookup.lookup_field == "supplier_name"
    assert vendor_mapping.lookup.lookup_return_field == "id"

    print("Supplier foreign-key mapping: PASSED")

    print("\nStructured Mapping Result:\n")
    print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    test_structured_mapping()
