
from decimal import Decimal


# Purchase order validation rules

MIN_QUANTITY = Decimal("0.001")
MIN_UNIT_PRICE = Decimal("0.00")

ALLOWED_PURCHASE_ORDER_STATUSES = {
    "draft",
    "sent",
    "confirmed",
    "partially_received",
    "received",
    "cancelled",
}


# Fields that must be present in every purchase order
REQUIRED_PO_FIELDS = {
    "order_number",
    "supplier",
    "order_date",
}


# Fields that must be present in every purchase order item
REQUIRED_PO_ITEM_FIELDS = {
    "material",
    "ordered_quantity",
    "unit",
    "unit_price",
}
