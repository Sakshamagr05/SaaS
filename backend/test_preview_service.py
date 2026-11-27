
from sqlmodel import Session

from src.database import engine
from src.services.imports.preview_service import (
    generate_purchase_order_preview,
)


ACCOUNT_ID = 1

MAPPING = {
    "PO No.": "order_number",
    "Vendor": "supplier",
    "Date": "order_date",
    "Item": "material",
    "Qty": "ordered_quantity",
    "UOM": "unit",
    "Price": "unit_price",
}


def test_preview_service():

    rows = [
        # PO-001: Already exists in your database
        {
            "PO No.": "P0-TEST-001",
            "Vendor": "ABC Steel Traders",
            "Date": "2026-11-18",
            "Item": "Mild Steel Sheet",
            "Qty": "100",
            "UOM": "kg",
            "Price": "82.50",
        },

        # PO-002: New and valid
        {
            "PO No.": "IMPORT-PREVIEW-TEST-001",
            "Vendor": "ABC Steel Traders",
            "Date": "2026-11-18",
            "Item": "Mild Steel Sheet",
            "Qty": "50",
            "UOM": "kg",
            "Price": "82.50",
        },

        # PO-003: First valid item
        {
            "PO No.": "IMPORT-PREVIEW-TEST-002",
            "Vendor": "ABC Steel Traders",
            "Date": "2026-11-18",
            "Item": "Mild Steel Sheet",
            "Qty": "100",
            "UOM": "kg",
            "Price": "82.50",
        },

        # PO-003: Second item is invalid
        {
            "PO No.": "IMPORT-PREVIEW-TEST-002",
            "Vendor": "ABC Steel Traders",
            "Date": "2026-11-18",
            "Item": "Unknown Material",
            "Qty": "20",
            "UOM": "kg",
            "Price": "100",
        },
    ]

    with Session(engine) as session:

        result = generate_purchase_order_preview(
            session=session,
            account_id=ACCOUNT_ID,
            rows=rows,
            mapping=MAPPING,
        )

        print("\nCOMPLETE IMPORT PREVIEW")
        print(result)

        # TEST 1: Three purchase orders identified
        assert result["total_orders"] == 3

        # TEST 2: Only one PO accepted
        assert result["accepted_count"] == 1
        assert (
            result["accepted_orders"][0]["order_number"]
            == "IMPORT-PREVIEW-TEST-001"
        )

        # TEST 3: Existing PO rejected
        assert any(
            order["order_number"] == "P0-TEST-001"
            for order in result["rejected_orders"]
        )

        # TEST 4: Entire PO rejected due to one invalid item
        rejected_po = next(
            order
            for order in result["rejected_orders"]
            if order["order_number"] == "IMPORT-PREVIEW-TEST-002"
        )

        assert rejected_po["total_items"] == 2
        assert rejected_po["invalid_items"] == 1

        # TEST 5: Total spreadsheet rows
        assert result["total_rows"] == 4

        print("\nAll preview service tests passed!")


if __name__ == "__main__":
    test_preview_service()
