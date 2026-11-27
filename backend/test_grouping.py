
from src.services.imports.grouping_engine import (
    group_purchase_order_rows,
)


validated_rows = [
    # PO-001: First valid item
    {
        "is_valid": True,
        "data": {
            "order_number": "PO-001",
            "material_name": "Mild Steel Sheet",
            "ordered_quantity": 100,
        },
        "errors": [],
    },

    # PO-001: Second valid item
    {
        "is_valid": True,
        "data": {
            "order_number": "PO-001",
            "material_name": "Copper",
            "ordered_quantity": 50,
        },
        "errors": [],
    },

    # PO-001: Invalid item
    {
        "is_valid": False,
        "data": {
            "order_number": "PO-001",
            "material_name": None,
            "ordered_quantity": None,
        },
        "errors": ["Material does not exist."],
    },

    # PO-002: Valid item
    {
        "is_valid": True,
        "data": {
            "order_number": "PO-002",
            "material_name": "Mild Steel Sheet",
            "ordered_quantity": 30,
        },
        "errors": [],
    },

    # Row without PO number
    {
        "is_valid": False,
        "data": {
            "order_number": None,
        },
        "errors": ["Purchase order number is required."],
    },
]


result = group_purchase_order_rows(validated_rows)

print("\nGROUPING RESULT")
print(result)


# TEST 1: Two purchase orders identified
assert result["total_orders"] == 2

# TEST 2: PO-001 rejected completely
assert result["rejected_count"] == 1
assert result["rejected_orders"][0]["order_number"] == "PO-001"
assert result["rejected_orders"][0]["total_items"] == 3
assert result["rejected_orders"][0]["invalid_items"] == 1

# TEST 3: PO-002 accepted
assert result["accepted_count"] == 1
assert result["accepted_orders"][0]["order_number"] == "PO-002"

# TEST 4: Row without PO number reported separately
assert len(result["rows_without_order_number"]) == 1

print("\nAll grouping tests passed!")
