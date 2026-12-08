
from services.schema_provider import SchemaProvider

schema = SchemaProvider.get_procurement_schema()

print("Schema:", schema.schema_name)

for entity in schema.entities:
    print(f"\nEntity: {entity.entity_type}")
    print(f"Table: {entity.table_name}")

    for field in entity.fields:
        print(
            f"  {field.name} | "
            f"{field.data_type} | "
            f"Required: {field.required} | "
            f"Foreign Key: {field.is_foreign_key}"
        )

print("\nRelationships:")

for relationship in schema.relationships:
    print(
        f"{relationship.parent_entity} -> "
        f"{relationship.child_entity} | "
        f"{relationship.relationship_type}"
    )
