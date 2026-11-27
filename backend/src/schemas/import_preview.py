
from datetime import date
from datetime import datetime
from decimal import Decimal


from sqlmodel import SQLModel


class PurchaseOrderPreviewItem(SQLModel):
    order_number: str
    supplier_id: int
    supplier_name: str

    order_date: date
    expected_delivery_date: date | None = None

    status: str
    notes: str | None = None

    material_id: int
    material_name: str

    ordered_quantity: Decimal
    unit: str
    unit_price: Decimal


class AcceptedPurchaseOrder(SQLModel):
    order_number: str
    status: str
    total_items: int
    items: list[PurchaseOrderPreviewItem]


class RowValidationError(SQLModel):
    row_number: int | None = None
    errors: list[str]


class RejectedPurchaseOrder(SQLModel):
    order_number: str
    status: str
    total_items: int
    valid_items: int
    invalid_items: int
    errors: list[RowValidationError]


class RowWithoutOrderNumber(SQLModel):
    row_number: int
    errors: list[str]


class PurchaseOrderImportPreviewResponse(SQLModel):
    accepted_orders: list[AcceptedPurchaseOrder]
    rejected_orders: list[RejectedPurchaseOrder]

    rows_without_order_number: list[RowWithoutOrderNumber]

    total_orders: int
    accepted_count: int
    rejected_count: int
    total_rows: int

class ImportedPurchaseOrder(SQLModel):
    purchase_order_id: int
    order_number: str
    supplier_id: int
    total_items: int
    status: str



class PurchaseOrderImportResponse(SQLModel):
    status: str
    message: str

    total_orders: int
    imported_count: int
    rejected_count: int

    imported_orders: list[ImportedPurchaseOrder]
    rejected_orders: list[RejectedPurchaseOrder]

    imported_at: datetime

