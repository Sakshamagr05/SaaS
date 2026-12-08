
from services.schema_provider import SchemaProvider


# Test 1: Retrieve a single entity
print("\n--- Single Entity ---")

entity = SchemaProvider.get_entity("purchase_order")

print("Entity:", entity.entity_type)
print("Table:", entity.table_name)

for field in entity.fields:
    print("-", field.name, field.data_type)


# Test 2: Retrieve entity with relationships
print("\n--- Entity With Relationships ---")

schema = SchemaProvider.get_entity_with_relationships(
    "purchase_order"
)

print("Entities:")

for entity in schema.entities:
    print("-", entity.entity_type)

print("\nRelationships:")

for relationship in schema.relationships:
    print(
        relationship.parent_entity,
        "->",
        relationship.child_entity
    )
