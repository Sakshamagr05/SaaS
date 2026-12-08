
from pydantic import ValidationError

from schemas.mapping import (
    SourceColumnRef,
    FieldMapping,
    LookupRequirement,
)


source = SourceColumnRef(
    sheet_name="Purchase Orders",
    column_id="column_0",
    column_name="PO Number",
    column_position=0,
)


def test_valid_mapping():
    mapping = FieldMapping(
        source_column=source,
        target_entity="purchase_order",
        target_field="order_number",
        confidence=0.95,
        reasoning="Purchase order number mapping.",
        status="mapped",
    )

    print("Valid mapping: PASSED")


def test_invalid_confidence():
    try:
        FieldMapping(
            source_column=source,
            target_entity="purchase_order",
            target_field="order_number",
            confidence=1.5,
            reasoning="Invalid confidence.",
            status="mapped",
        )
    except ValidationError:
        print("Invalid confidence: PASSED")


def test_unmapped_with_target():
    try:
        FieldMapping(
            source_column=source,
            target_entity="purchase_order",
            target_field="order_number",
            confidence=0.5,
            reasoning="Unmapped field.",
            status="unmapped",
        )
    except ValidationError:
        print("Unmapped field validation: PASSED")


def test_mapped_without_target():
    try:
        FieldMapping(
            source_column=source,
            target_entity="purchase_order",
            confidence=0.8,
            reasoning="Missing target.",
            status="mapped",
        )
    except ValidationError:
        print("Missing target validation: PASSED")


def test_valid_lookup():
    mapping = FieldMapping(
        source_column=source,
        target_entity="purchase_order",
        target_field="supplier_id",
        confidence=0.95,
        reasoning="Supplier lookup.",
        status="mapped",
        lookup=LookupRequirement(
            lookup_entity="supplier",
            lookup_field="supplier_name",
            lookup_return_field="id",
        ),
    )

    print("Valid lookup: PASSED")


if __name__ == "__main__":
    test_valid_mapping()
    test_invalid_confidence()
    test_unmapped_with_target()
    test_mapped_without_target()
    test_valid_lookup()
