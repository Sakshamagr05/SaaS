from services.schema_provider import SchemaProvider

schema = SchemaProvider.get_procurement_schema()

for entity in schema.entities:
    for field in entity.fields:

        if field.is_foreign_key:
            print(f"\nTarget Entity: {entity.entity_type}")
            print("Target Field:", field.name)
            print("Related Entity:", field.related_entity)
            print("Lookup Field:", field.lookup_field)
            print("Return Field:", field.lookup_return_field)