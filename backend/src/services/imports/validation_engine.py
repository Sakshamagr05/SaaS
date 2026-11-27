
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from sqlmodel import Session

from src.services.imports.validation_config import (
    MIN_QUANTITY,
    MIN_UNIT_PRICE,
    ALLOWED_PURCHASE_ORDER_STATUSES,
)
from src.services.imports.reference_resolver import (
    resolve_supplier,
    resolve_material,
)


def validate_date(value, field_name: str) -> tuple[date | None, str | None]:
    """Convert a spreadsheet value into a Python date."""

    if value is None or str(value).strip() == "":
        return None, f"{field_name} is required."

    if isinstance(value, datetime):
        return value.date(), None

    if isinstance(value, date):
        return value, None

    try:
        parsed_date = date.fromisoformat(str(value).strip())
        return parsed_date, None
    except ValueError:
        return None, f"{field_name} must be a valid date (YYYY-MM-DD)."


def validate_decimal(
    value,
    field_name: str,
    minimum: Decimal,
) -> tuple[Decimal | None, str | None]:
    """Convert and validate a decimal value."""

    if value is None or str(value).strip() == "":
        return None, f"{field_name} is required."

    try:
        parsed_value = Decimal(str(value).strip())

        if not parsed_value.is_finite():
            return None, f"{field_name} must be a finite number."

        if parsed_value < minimum:
            return None, f"{field_name} must be at least {minimum}."

        return parsed_value, None

    except (InvalidOperation, ValueError):
        return None, f"{field_name} must be a valid number."


def validate_purchase_order_status(value) -> tuple[str | None, str | None]:
    """Validate an imported purchase order status."""

    if value is None or str(value).strip() == "":
        return "draft", None

    status = str(value).strip().lower()

    if status in {"received", "partially_received"}:
        return None, (
            f"Status '{status}' cannot be imported directly. "
            "Use the shipment receiving workflow."
        )

    if status not in ALLOWED_PURCHASE_ORDER_STATUSES:
        return None, f"Invalid purchase order status: '{status}'."

    return status, None


def validate_purchase_order_row(
    session: Session,
    account_id: int,
    row: dict,
    mapping: dict[str, str],
) -> dict:
    """
    Validate one spreadsheet row and return normalized data.

    mapping format:
    {
        "PO No.": "order_number",
        "Vendor": "supplier",
        "Date": "order_date",
        "Item": "material",
        "Qty": "ordered_quantity",
        "UOM": "unit",
        "Price": "unit_price"
    }
    """

    errors = []

    # 1. Convert spreadsheet columns to canonical fields
    normalized_row = {}

    for column, canonical_field in mapping.items():
        normalized_row[canonical_field] = row.get(column)

    # 2. Validate purchase order number
    order_number = normalized_row.get("order_number")

    if order_number is None or not str(order_number).strip():
        errors.append("Purchase order number is required.")
        order_number = None
    else:
        order_number = str(order_number).strip()

    # 3. Resolve supplier
    supplier_name = normalized_row.get("supplier")
    supplier = None

    if supplier_name is None or not str(supplier_name).strip():
        errors.append("Supplier name is required.")
    else:
        supplier = resolve_supplier(
            session,
            account_id,
            str(supplier_name),
        )

        if supplier is None:
            errors.append(
                f"Supplier '{supplier_name}' does not exist "
                "in this account."
            )

    # 4. Validate order date
    order_date, date_error = validate_date(
        normalized_row.get("order_date"),
        "Order date",
    )

    if date_error:
        errors.append(date_error)

    # 5. Validate expected delivery date (optional)
    expected_delivery_date = None

    expected_date_value = normalized_row.get(
        "expected_delivery_date"
    )

    if (
        expected_date_value is not None
        and str(expected_date_value).strip()
    ):
        expected_delivery_date, expected_error = validate_date(
            expected_date_value,
            "Expected delivery date",
        )

        if expected_error:
            errors.append(expected_error)

    if (
        order_date is not None
        and expected_delivery_date is not None
        and expected_delivery_date < order_date
    ):
        errors.append(
            "Expected delivery date cannot be earlier than order date."
        )

    # 6. Validate status
    status, status_error = validate_purchase_order_status(
        normalized_row.get("status")
    )

    if status_error:
        errors.append(status_error)

    # 7. Resolve material
    material_name = normalized_row.get("material")
    material = None

    if material_name is None or not str(material_name).strip():
        errors.append("Material name is required.")
    else:
        material = resolve_material(
            session,
            account_id,
            str(material_name),
        )

        if material is None:
            errors.append(
                f"Material '{material_name}' does not exist "
                "in this account."
            )

    # 8. Validate ordered quantity
    quantity, quantity_error = validate_decimal(
        normalized_row.get("ordered_quantity"),
        "Ordered quantity",
        MIN_QUANTITY,
    )

    if quantity_error:
        errors.append(quantity_error)

    # 9. Validate unit
    unit_value = normalized_row.get("unit")

    if unit_value is None or not str(unit_value).strip():
        errors.append("Unit is required.")
        unit = None
    else:
        unit = str(unit_value).strip()

    # 10. Validate unit price
    unit_price, price_error = validate_decimal(
        normalized_row.get("unit_price"),
        "Unit price",
        MIN_UNIT_PRICE,
    )

    if price_error:
        errors.append(price_error)

    # 11. Prepare normalized data
    validated_data = {
        "order_number": order_number,
        "supplier_id": supplier.id if supplier else None,
        "supplier_name": supplier.supplier_name if supplier else None,
        "order_date": order_date,
        "expected_delivery_date": expected_delivery_date,
        "status": status,
        "notes": normalized_row.get("notes"),
        "material_id": material.id if material else None,
        "material_name": material.material_name if material else None,
        "ordered_quantity": quantity,
        "unit": unit,
        "unit_price": unit_price,
    }

    return {
        "is_valid": len(errors) == 0,
        "data": validated_data,
        "errors": errors,
    }

