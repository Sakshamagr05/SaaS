
from sqlmodel import Session

from src.database import engine
from src.services.imports.validation_engine import (
    validate_purchase_order_row,
)


ACCOUNT_ID = 1

MAPPING = {
    "PO No.": "order_number",
    "Vendor": "supplier",
    "Date": "order_date",
    "Expected Delivery": "expected_delivery_date",
    "Item": "material",
    "Qty": "ordered_quantity",
    "UOM": "unit",
    "Price": "unit_price",
}


def test_purchase_order_validation():

    with Session(engine) as session:

        # TEST 1: Valid purchase order row
        valid_row = {
            "PO No.": "PO-TEST-001",
            "Vendor": "ABC Steel Traders",
            "Date": "2026-11-18",
            "Expected Delivery": "2026-11-25",
            "Item": "Mild Steel Sheet",
            "Qty": "100.000",
            "UOM": "kg",
            "Price": "82.50",
        }

        result = validate_purchase_order_row(
            session,
            ACCOUNT_ID,
            valid_row,
            MAPPING,
        )

        print("\nTEST 1: Valid Purchase Order")
        print(result)

        assert result["is_valid"] is True
        assert result["errors"] == []
        assert result["data"]["supplier_id"] == 7
        assert result["data"]["material_id"] == 1

        print("TEST 1 PASSED")

        # TEST 2: Invalid purchase order row
        invalid_row = {
            "PO No.": "PO-TEST-002",
            "Vendor": "Unknown Supplier",
            "Date": "invalid-date",
            "Expected Delivery": "2026-11-10",
            "Item": "Unknown Material",
            "Qty": "0",
            "UOM": "",
            "Price": "-50",
        }

        result = validate_purchase_order_row(
            session,
            ACCOUNT_ID,
            invalid_row,
            MAPPING,
        )

        print("\nTEST 2: Invalid Purchase Order")
        print(result)

        assert result["is_valid"] is False
        assert len(result["errors"]) >= 6

        print("TEST 2 PASSED")

        print("\nAll purchase order row validation tests passed!")


if __name__ == "__main__":
    test_purchase_order_validation()
