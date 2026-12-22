from uuid import uuid4

from models.mapping_memory import MappingMemory

memory = MappingMemory(
    account_id=uuid4(),
    source_entity="purchase_order",
    target_entity="purchase_order",
    source_column="Supplier Name",
    target_field="supplier_id",
    mapping_type="lookup",
    mapping_config={
        "lookup_entity": "supplier",
        "lookup_field": "supplier_name",
        "return_field": "id"
    },
    confidence=0.98,
    usage_count=1
)

print("Memory ID:", memory.id)
print("Account ID:", memory.account_id)
print("Source Column:", memory.source_column)
print("Target Field:", memory.target_field)
print("Mapping Type:", memory.mapping_type)
print("Confidence:", memory.confidence)