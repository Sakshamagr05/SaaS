
from schemas.target_schema import (
    TargetField,
    TargetEntity,
    EntityRelationship,
    TargetSchema,
)


class SchemaProvider:

    @staticmethod
    def get_procurement_schema() -> TargetSchema:

        entities = [

            # Purchase Order
            TargetEntity(
                entity_type="purchase_order",
                table_name="purchase_orders",
                description="Represents a purchase order created for a supplier.",
                fields=[
                    TargetField(
                        name="order_number",
                        data_type="string",
                        description="Unique purchase order number within an account.",
                        required=True,
                        nullable=False,
                    ),
                    TargetField(
                        name="supplier_id",
                        data_type="integer",
                        description="Reference to the supplier associated with this purchase order.",
                        required=True,
                        nullable=False,
                        is_foreign_key=True,
                        related_entity="supplier",
                        lookup_field="supplier_name",
                        lookup_return_field="id",
                    ),
                    TargetField(
                        name="order_date",
                        data_type="date",
                        description="Date on which the purchase order was created.",
                        required=True,
                        nullable=False,
                    ),
                    TargetField(
                        name="expected_delivery_date",
                        data_type="date",
                        description="Expected date of delivery.",
                    ),
                    TargetField(
                        name="status",
                        data_type="string",
                        description="Current purchase order status.",
                        default_value="draft",
                    ),
                    TargetField(
                        name="notes",
                        data_type="string",
                        description="Additional notes about the purchase order.",
                    ),
                ],
            ),

            # Purchase Order Item
            TargetEntity(
                entity_type="purchase_order_item",
                table_name="purchase_order_items",
                description="Represents an individual material item within a purchase order.",
                fields=[
                    TargetField(
                        name="material_id",
                        data_type="integer",
                        description="Reference to the material being ordered.",
                        required=True,
                        nullable=False,
                        is_foreign_key=True,
                        related_entity="material",
                        lookup_field="material_name",
                        lookup_return_field="id",
                    ),
                    TargetField(
                        name="ordered_quantity",
                        data_type="decimal",
                        description="Quantity of material ordered.",
                        required=True,
                        nullable=False,
                    ),
                    TargetField(
                        name="unit",
                        data_type="string",
                        description="Unit of measurement such as kg, pcs, or litres.",
                        required=True,
                        nullable=False,
                    ),
                    TargetField(
                        name="unit_price",
                        data_type="decimal",
                        description="Price per unit of the material.",
                        required=True,
                        nullable=False,
                    ),
                ],
            ),

            # Supplier
            TargetEntity(
                entity_type="supplier",
                table_name="suppliers",
                description="Represents a supplier who provides materials to the business.",
                fields=[
                    TargetField(
                        name="supplier_name",
                        data_type="string",
                        description="Name of the supplier.",
                        required=True,
                        nullable=False,
                    ),
                    TargetField(
                        name="email",
                        data_type="string",
                        description="Supplier email address.",
                    ),
                    TargetField(
                        name="phone",
                        data_type="string",
                        description="Supplier contact number.",
                    ),
                    TargetField(
                        name="address",
                        data_type="string",
                        description="Supplier business address.",
                    ),
                ],
            ),

            # Material
            TargetEntity(
                entity_type="material",
                table_name="materials",
                description="Represents a raw material or product managed by the business.",
                fields=[
                    TargetField(
                        name="material_name",
                        data_type="string",
                        description="Name of the material.",
                        required=True,
                        nullable=False,
                    ),
                    TargetField(
                        name="sku",
                        data_type="string",
                        description="Stock keeping unit identifying the material.",
                        required=True,
                        nullable=False,
                    ),
                    TargetField(
                        name="unit",
                        data_type="string",
                        description="Default unit of measurement.",
                        default_value="pcs",
                    ),
                    TargetField(
                        name="unit_cost",
                        data_type="decimal",
                        description="Default cost per unit of the material.",
                        default_value="0.00",
                    ),
                ],
            ),
        ]

        relationships = [
            EntityRelationship(
                parent_entity="purchase_order",
                child_entity="purchase_order_item",
                relationship_type="one-to-many",
                parent_key="id",
                child_key="purchase_order_id",
            ),
            EntityRelationship(
                parent_entity="supplier",
                child_entity="purchase_order",
                relationship_type="one-to-many",
                parent_key="id",
                child_key="supplier_id",
            ),
            EntityRelationship(
                parent_entity="material",
                child_entity="purchase_order_item",
                relationship_type="one-to-many",
                parent_key="id",
                child_key="material_id",
            ),
        ]

        return TargetSchema(
            schema_name="procurement",
            entities=entities,
            relationships=relationships,
        )


    @staticmethod
    def get_entity(entity_type: str) -> TargetEntity:
        schema = SchemaProvider.get_procurement_schema()

        for entity in schema.entities:
            if entity.entity_type == entity_type:
                return entity

        raise ValueError(
            f"Unknown entity type: {entity_type}"
        )

    @staticmethod
    def get_entity_with_relationships(
        entity_type: str
    ) -> TargetSchema:

        schema = SchemaProvider.get_procurement_schema()

        entity = next(
            (
                item for item in schema.entities
                if item.entity_type == entity_type
            ),
            None
        )

        if entity is None:
            raise ValueError(
                f"Unknown entity type: {entity_type}"
            )

        related_entity_types = set()

        for relationship in schema.relationships:
            if relationship.parent_entity == entity_type:
                related_entity_types.add(
                    relationship.child_entity
                )

            if relationship.child_entity == entity_type:
                related_entity_types.add(
                    relationship.parent_entity
                )

        selected_entities = [
            item for item in schema.entities
            if item.entity_type == entity_type
            or item.entity_type in related_entity_types
        ]

        selected_relationships = [
            relationship
            for relationship in schema.relationships
            if (
                relationship.parent_entity == entity_type
                or relationship.child_entity == entity_type
            )
        ]

        return TargetSchema(
            schema_name=schema.schema_name,
            entities=selected_entities,
            relationships=selected_relationships,
        )
