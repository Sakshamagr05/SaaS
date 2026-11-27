
from sqlmodel import Session, select

from src.database import engine
from src.models.purchase_order import PurchaseOrder

from src.services.imports.duplicate_checker import (
    check_existing_purchase_orders,
)


ACCOUNT_ID = 1


def test_duplicate_checker():

    with Session(engine) as session:

        # Get an actual existing PO number from the database
        existing_number = session.exec(
            select(PurchaseOrder.order_number).where(
                PurchaseOrder.account_id == ACCOUNT_ID
            )
        ).first()

        assert existing_number is not None, (
            "No purchase orders found for account 1. "
            "Create a test PO before running this test."
        )

        # TEST 1: Existing and non-existing PO numbers
        result = check_existing_purchase_orders(
            session,
            ACCOUNT_ID,
            [
                existing_number,
                "PO-NON-EXISTENT-999",
            ],
        )

        print("\nTEST 1: Existing PO Detection")
        print("Existing PO:", existing_number)
        print("Detected duplicates:", result)

        assert result == {existing_number}

        print("TEST 1 PASSED")

        # TEST 2: Empty input
        result = check_existing_purchase_orders(
            session,
            ACCOUNT_ID,
            [],
        )

        assert result == set()

        print("TEST 2 PASSED: Empty input")

        # TEST 3: Different account
        result = check_existing_purchase_orders(
            session,
            999999,
            [existing_number],
        )

        assert result == set()

        print("TEST 3 PASSED: Account isolation")

        print("\nAll duplicate checker tests passed!")


if __name__ == "__main__":
    test_duplicate_checker()
