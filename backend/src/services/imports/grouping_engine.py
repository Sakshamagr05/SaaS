
from collections import defaultdict


def group_purchase_order_rows(
    validated_rows: list[dict],
) -> dict:
    """
    Group validated spreadsheet rows by purchase order number.

    Reject the complete PO if any of its rows are invalid.
    """

    grouped_orders = defaultdict(list)
    rows_without_order_number = []

    # 1. Group rows by purchase order number
    for index, result in enumerate(validated_rows, start=1):

        data = result.get("data", {})
        order_number = data.get("order_number")

        if not order_number:
            rows_without_order_number.append({
                "row_number": index,
                "errors": result.get(
                    "errors",
                    ["Purchase order number is missing."]
                ),
            })
            continue

        grouped_orders[order_number].append({
            "row_number": index,
            "data": data,
            "errors": result.get("errors", []),
            "is_valid": result.get("is_valid", False),
        })

    accepted_orders = []
    rejected_orders = []

    # 2. Validate each complete purchase order group
    for order_number, rows in grouped_orders.items():

        invalid_rows = [
            row for row in rows
            if not row["is_valid"]
        ]

        if invalid_rows:
            rejected_orders.append({
                "order_number": order_number,
                "status": "rejected",
                "total_items": len(rows),
                "valid_items": len(rows) - len(invalid_rows),
                "invalid_items": len(invalid_rows),
                "errors": [
                    {
                        "row_number": row["row_number"],
                        "errors": row["errors"],
                    }
                    for row in invalid_rows
                ],
            })

        else:
            accepted_orders.append({
                "order_number": order_number,
                "status": "accepted",
                "total_items": len(rows),
                "items": [
                    row["data"] for row in rows
                ],
            })

    return {
        "accepted_orders": accepted_orders,
        "rejected_orders": rejected_orders,
        "rows_without_order_number": rows_without_order_number,
        "total_orders": len(grouped_orders),
        "accepted_count": len(accepted_orders),
        "rejected_count": len(rejected_orders),
    }
