
from schemas.mapping import (
    SourceColumnRef,
    LookupRequirement,
    FieldMapping,
    EntityMapping,
    RelationshipMapping,
    MappingResult,
)


# Source columns from the Purchase Orders sheet
po_number = SourceColumnRef(
    sheet_name="Purchase Orders",
    column_id="column_0",
    column_name="PO Number",
    column_position=0,
)

supplier_name = SourceColumnRef(
    sheet_name="Purchase Orders",
    column_id="column_1",
    column_name="Supplier Name",
    column_position=1,
)

order_date = SourceColumnRef(
    sheet_name="Purchase Orders",
    column_id="column_2",
    column_name="Order Date",
    column_position=2,
)


# Source columns from the PO Items sheet
item_po_number = SourceColumnRef(
    sheet_name="PO Items",
    column_id="column_0",
    column_name="PO Number",
    column_position=0,
)

material_name = SourceColumnRef(
    sheet_name="PO Items",
    column_id="column_1",
    column_name="Material",
    column_position=1,
)

quantity = SourceColumnRef(
    sheet_name="PO Items",
    column_id="column_2",
    column_name="Quantity",
    column_position=2,
)


# Purchase Order mappings
purchase_order_mapping = EntityMapping(
    source_sheet_name="Purchase Orders",
    target_entity="purchase_order",
    field_mappings=[
        FieldMapping(
            source_column=po_number,
            target_entity="purchase_order",
            target_field="order_number",
            confidence=0.99,
            reasoning="PO Number represents the purchase order identifier.",
            status="mapped",
        ),
        FieldMapping(
            source_column=supplier_name,
            target_entity="purchase_order",
            target_field="supplier_id",
            confidence=0.96,
            reasoning="Supplier Name identifies the associated supplier.",
            status="mapped",
            lookup=LookupRequirement(
                lookup_entity="supplier",
                lookup_field="supplier_name",
                lookup_return_field="id",
            ),
        ),
        FieldMapping(
            source_column=order_date,
            target_entity="purchase_order",
            target_field="order_date",
            confidence=0.99,
            reasoning="Order Date matches the purchase order date.",
            status="mapped",
        ),
    ],
)


# Purchase Order Item mappings
purchase_order_item_mapping = EntityMapping(
    source_sheet_name="PO Items",
    target_entity="purchase_order_item",
    field_mappings=[
        FieldMapping(
            source_column=material_name,
            target_entity="purchase_order_item",
            target_field="material_id",
            confidence=0.95,
            reasoning="Material identifies the ordered material.",
            status="mapped",
            lookup=LookupRequirement(
                lookup_entity="material",
                lookup_field="material_name",
                lookup_return_field="id",
            ),
        ),
        FieldMapping(
            source_column=quantity,
            target_entity="purchase_order_item",
            target_field="ordered_quantity",
            confidence=0.98,
            reasoning="Quantity represents the ordered material quantity.",
            status="mapped",
        ),
    ],
)


# Parent-child relationship
po_relationship = RelationshipMapping(
    parent_entity="purchase_order",
    child_entity="purchase_order_item",
    parent_source_column=po_number,
    child_source_column=item_po_number,
    parent_key="order_number",
    child_key="purchase_order_id",
    confidence=0.97,
    reasoning="Both sheets share PO Number, connecting each item to its purchase order.",
)


# Complete mapping result
result = MappingResult(
    entity_mappings=[
        purchase_order_mapping,
        purchase_order_item_mapping,
    ],
    relationship_mappings=[
        po_relationship,
    ],
    notes=[
        "Supplier and material IDs require backend lookup.",
        "Purchase Order Items are linked through PO Number.",
    ],
)


print("Mapping schema validation successful!")
print("\nComplete Mapping Result:")
print(result.model_dump_json(indent=4))
