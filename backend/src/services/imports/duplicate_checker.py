
from sqlmodel import Session, select

from src.models.purchase_order import PurchaseOrder


def check_existing_purchase_orders(
    session: Session,
    account_id: int,
    order_numbers: list[str],
) -> set[str]:
    """
    Find purchase order numbers that already exist
    for the given account.
    """

    if not order_numbers:
        return set()

    statement = select(PurchaseOrder.order_number).where(
        PurchaseOrder.account_id == account_id,
        PurchaseOrder.order_number.in_(order_numbers),
    )

    existing_numbers = session.exec(statement).all()

    return set(existing_numbers)
