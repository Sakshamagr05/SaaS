
from services.schema_provider import SchemaProvider


def validate_schema():

    schema = SchemaProvider.get_procurement_schema()

    entity_types = {
        entity.entity_type for entity in schema.entities
    }

    table_names = [
        entity.table_name for entity in schema.entities
    ]

    # Check unique entity types
    assert len(entity_types) == len(schema.entities), (
        "Duplicate entity types found"
    )

    # Check unique table names
    assert len(set(table_names)) == len(table_names), (
        "Duplicate table names found"
    )

    # Check relationships
    for relationship in schema.relationships:
        assert relationship.parent_entity in entity_types
        assert relationship.child_entity in entity_types

    # Check foreign-key lookup configurations
    for entity in schema.entities:
        for field in entity.fields:

            if field.is_foreign_key:
                assert field.related_entity
                assert field.lookup_field
                assert field.lookup_return_field

                assert field.related_entity in entity_types

    print("Schema validation successful!")
    print("Entities:", len(schema.entities))
    print("Relationships:", len(schema.relationships))


if __name__ == "__main__":
    validate_schema()
