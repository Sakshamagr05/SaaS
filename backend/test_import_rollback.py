
from datetime import date
from decimal import Decimal

from sqlmodel import Session, select

from src.database import engine
from src.models.purchase_order import PurchaseOrder
from src.services.imports.import_service import import_purchase_orders


test_orders = [
    {
        "order_number": "ROLLBACK-TEST-001",
        "status": "accepted",
        "total_items": 1,
        "items": [
            {
                "supplier_id": 7,
                "order_date": date(2026, 11, 19),
                "expected_delivery_date": None,
                "status": "draft",
                "notes": None,
                "material_id": 1,
                "ordered_quantity": Decimal("10.000"),
                "unit": "kg",
                "unit_price": Decimal("82.50"),
            }
        ],
    },
    {
        "order_number": "ROLLBACK-TEST-002",
        "status": "accepted",
        "total_items": 1,
        "items": [
            {
                "supplier_id": 7,
                "order_date": date(2026, 11, 19),
                "expected_delivery_date": None,
                "status": "draft",
                "notes": None,
                "material_id": 999999,
                "ordered_quantity": Decimal("20.000"),
                "unit": "kg",
                "unit_price": Decimal("82.50"),
            }
        ],
    },
]

with Session(engine) as session:

    try:
        import_purchase_orders(
            session=session,
            account_id=1,
            accepted_orders=test_orders,
        )

        print("Unexpected: Import succeeded.")

    except ValueError as exc:
        print("Expected import failure:", exc)

    # Verify neither purchase order was saved
    statement = select(PurchaseOrder.order_number).where(
        PurchaseOrder.account_id == 1,
        PurchaseOrder.order_number.in_([
            "ROLLBACK-TEST-001",
            "ROLLBACK-TEST-002",
        ]),
    )

    remaining_orders = session.exec(statement).all()

    print("Remaining test orders:", remaining_orders)

    if not remaining_orders:
        print("SUCCESS: Complete transaction rollback verified!")
    else:
        print("FAILED: Some test orders remain in the database.")
