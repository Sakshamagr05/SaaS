
from schemas.mapping import (
    MappingResult,
    EntityMapping,
    FieldMapping,
    SourceColumnRef,
    LookupRequirement,
    RelationshipMapping,
)
from services.schema_provider import SchemaProvider
from services.mapping_quality_service import MappingQualityService


target_schema = SchemaProvider.get_procurement_schema()


def source(name, position):
    return SourceColumnRef(
        sheet_name=None,
        column_id=f"column_{position}",
        column_name=name,
        column_position=position,
    )


def field_mapping(
    name,
    position,
    entity,
    target_field,
    confidence=0.95,
    status="mapped",
    lookup=None,
):
    return FieldMapping(
        source_column=source(name, position),
        target_entity=entity,
        target_field=target_field,
        confidence=confidence,
        reasoning="Quality test mapping",
        status=status,
        lookup=lookup,
    )


def create_complete_mapping(include_relationship=True):
    supplier_lookup = LookupRequirement(
        lookup_entity="supplier",
        lookup_field="supplier_name",
        lookup_return_field="id",
    )

    material_lookup = LookupRequirement(
        lookup_entity="material",
        lookup_field="material_name",
        lookup_return_field="id",
    )

    purchase_order = EntityMapping(
        target_entity="purchase_order",
        field_mappings=[
            field_mapping(
                "PO Number", 0, "purchase_order", "order_number"
            ),
            field_mapping(
                "Supplier", 1, "purchase_order", "supplier_id",
                lookup=supplier_lookup,
            ),
            field_mapping(
                "Order Date", 2, "purchase_order", "order_date"
            ),
        ],
    )

    purchase_order_item = EntityMapping(
        target_entity="purchase_order_item",
        field_mappings=[
            field_mapping(
                "Material", 3, "purchase_order_item", "material_id",
                lookup=material_lookup,
            ),
            field_mapping(
                "Quantity", 4, "purchase_order_item", "ordered_quantity"
            ),
            field_mapping(
                "Unit", 5, "purchase_order_item", "unit"
            ),
            field_mapping(
                "Unit Price", 6, "purchase_order_item", "unit_price"
            ),
        ],
    )

    relationships = []

    if include_relationship:
        relationships.append(
            RelationshipMapping(
                parent_entity="purchase_order",
                child_entity="purchase_order_item",
                parent_source_column=source("PO Number", 0),
                child_source_column=source("PO Number", 0),
                parent_key="order_number",
                child_key="purchase_order_id",
                confidence=0.95,
                reasoning="Purchase order items belong to the PO.",
            )
        )

    return MappingResult(
        entity_mappings=[purchase_order, purchase_order_item],
        relationship_mappings=relationships,
    )


def run_test(name, mapping, expected_complete):
    result = MappingQualityService.analyze(
        mapping_result=mapping,
        target_schema=target_schema,
    )

    passed = result["is_complete"] == expected_complete

    if passed:
        print(f"{name}: PASSED")
    else:
        print(f"{name}: FAILED")
        print(result)


# 1. All required fields mapped with sufficient confidence.
run_test(
    "Complete mapping",
    create_complete_mapping(),
    True,
)


# 2. Missing required purchase order fields.
incomplete_mapping = MappingResult(
    entity_mappings=[
        EntityMapping(
            target_entity="purchase_order",
            field_mappings=[
                field_mapping(
                    "PO Number", 0, "purchase_order", "order_number"
                ),
            ],
        )
    ]
)

run_test(
    "Missing required fields",
    incomplete_mapping,
    False,
)


# 3. Low-confidence mapping.
low_confidence_mapping = create_complete_mapping()

low_confidence_mapping.entity_mappings[0].field_mappings[0].confidence = 0.40

run_test(
    "Low confidence mapping",
    low_confidence_mapping,
    False,
)


# 4. Mapping requiring human review.
review_mapping = create_complete_mapping()

review_mapping.entity_mappings[0].field_mappings[0].status = "needs_review"

run_test(
    "Human review required",
    review_mapping,
    False,
)


# 5. Missing relationship between mapped entities.
missing_relationship_mapping = create_complete_mapping(
    include_relationship=False
)

run_test(
    "Missing entity relationship",
    missing_relationship_mapping,
    False,
)


# 6. Print detailed quality report for incomplete mapping.

print("\n========== QUALITY REPORT ==========")

# Test incomplete mapping.
report = MappingQualityService.analyze(
    mapping_result=incomplete_mapping,
    target_schema=target_schema,
)

print("Incomplete mapping score:", report["quality_score"])
print("Complete:", report["is_complete"])
print("Missing required fields:", report["required_fields_missing"])
print("Issues:", report["issues"])

# Test complete mapping.
complete_report = MappingQualityService.analyze(
    mapping_result=create_complete_mapping(),
    target_schema=target_schema,
)

print("\nComplete mapping score:", complete_report["quality_score"])
print("Complete:", complete_report["is_complete"])

# Verify score boundaries.
assert 0 <= report["quality_score"] <= 100
assert 0 <= complete_report["quality_score"] <= 100
assert complete_report["quality_score"] > report["quality_score"]

print("\nQuality score calculation: PASSED")


print("\n========== RECOMMENDATION TESTS ==========")


def get_recommendations(mapping):
    report = MappingQualityService.analyze(
        mapping_result=mapping,
        target_schema=target_schema,
    )
    return report["recommendations"]


# 1. Missing required fields
recommendations = get_recommendations(incomplete_mapping)

assert any(
    item["type"] == "missing_required_field"
    for item in recommendations
)

print("Missing required field recommendation: PASSED")


# 2. Low-confidence mapping
low_confidence_mapping = create_complete_mapping()

low_confidence_mapping.entity_mappings[0].field_mappings[
    0
].confidence = 0.40

recommendations = get_recommendations(low_confidence_mapping)

assert any(
    item["type"] == "low_confidence"
    for item in recommendations
)

print("Low confidence recommendation: PASSED")


# 3. Human review required
review_mapping = create_complete_mapping()

review_mapping.entity_mappings[0].field_mappings[
    0
].status = "needs_review"

recommendations = get_recommendations(review_mapping)

assert any(
    item["type"] == "needs_review"
    for item in recommendations
)

print("Human review recommendation: PASSED")


# 4. Unmapped source column
unmapped_mapping = create_complete_mapping()

unmapped_mapping.entity_mappings[0].unmapped_columns.append(
    source("Extra Notes", 7)
)

recommendations = get_recommendations(unmapped_mapping)

assert any(
    item["type"] == "unmapped_column"
    for item in recommendations
)

print("Unmapped column recommendation: PASSED")


# 5. Missing relationship
missing_relationship_mapping = create_complete_mapping(
    include_relationship=False
)

recommendations = get_recommendations(
    missing_relationship_mapping
)

assert any(
    item["type"] == "missing_relationship"
    for item in recommendations
)

print("Missing relationship recommendation: PASSED")


print("\nAll recommendation tests passed!")
