
from sqlmodel import Session

from src.services.imports.validation_engine import (
    validate_purchase_order_row,
)

from src.services.imports.grouping_engine import (
    group_purchase_order_rows,
)

from src.services.imports.duplicate_checker import (
    check_existing_purchase_orders,
)


def generate_purchase_order_preview(
    session: Session,
    account_id: int,
    rows: list[dict],
    mapping: dict[str, str],
) -> dict:
    """
    Validate spreadsheet rows, group purchase orders,
    detect existing PO numbers and generate an import preview.

    Does not insert anything into the database.
    """

    # 1. Validate every spreadsheet row
    validated_rows = []

    for row in rows:
        result = validate_purchase_order_row(
            session=session,
            account_id=account_id,
            row=row,
            mapping=mapping,
        )

        validated_rows.append(result)

    # 2. Group rows belonging to the same PO
    preview = group_purchase_order_rows(validated_rows)

    # 3. Collect all PO numbers for duplicate checking
    order_numbers = [
        order["order_number"]
        for order in (
            preview["accepted_orders"]
            + preview["rejected_orders"]
        )
    ]

    existing_numbers = check_existing_purchase_orders(
        session=session,
        account_id=account_id,
        order_numbers=order_numbers,
    )

    # 4. Reject existing purchase orders
    remaining_accepted = []

    for order in preview["accepted_orders"]:

        if order["order_number"] in existing_numbers:
            preview["rejected_orders"].append({
                "order_number": order["order_number"],
                "status": "rejected",
                "total_items": order["total_items"],
                "valid_items": order["total_items"],
                "invalid_items": 0,
                "errors": [{
                    "row_number": None,
                    "errors": [
                        "Purchase order number already exists "
                        "in this account."
                    ],
                }],
            })

        else:
            remaining_accepted.append(order)

    preview["accepted_orders"] = remaining_accepted

    # 5. Update summary counts
    preview["accepted_count"] = len(
        preview["accepted_orders"]
    )

    preview["rejected_count"] = len(
        preview["rejected_orders"]
    )

    preview["total_orders"] = (
        preview["accepted_count"]
        + preview["rejected_count"]
    )

    preview["total_rows"] = len(rows)

    return preview
