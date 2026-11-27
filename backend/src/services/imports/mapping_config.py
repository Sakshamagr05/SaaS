
PURCHASE_ORDER_MAPPING = {
    "order_number": [
        "order_number",
        "order number",
        "po number",
        "po no",
        "po no.",
        "purchase order number",
        "purchase_order_number",
    ],
    "supplier": [
        "supplier",
        "supplier name",
        "vendor",
        "vendor name",
    ],
    "order_date": [
        "order_date",
        "order date",
        "po date",
        "date",
    ],
    "expected_delivery_date": [
        "expected_delivery_date",
        "expected delivery date",
        "delivery date",
        "expected date",
    ],
    "status": [
        "status",
        "order status",
    ],
    "notes": [
        "notes",
        "remarks",
        "description",
    ],
    "material": [
        "material",
        "material name",
        "item",
        "item name",
        "product",
        "product name",
    ],
    "ordered_quantity": [
        "ordered_quantity",
        "ordered quantity",
        "quantity",
        "qty",
        "order qty",
    ],
    "unit": [
        "unit",
        "uom",
        "measurement unit",
    ],
    "unit_price": [
        "unit_price",
        "unit price",
        "price",
        "rate",
        "price per unit",
    ],
}

REQUIRED_PURCHASE_ORDER_FIELDS = [
    "order_number",
    "supplier",
    "order_date",
]

REQUIRED_PURCHASE_ORDER_ITEM_FIELDS = [
    "material",
    "ordered_quantity",
    "unit",
    "unit_price",
]
