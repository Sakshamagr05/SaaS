
from datetime import date
from decimal import Decimal

from src.services.imports.validation_engine import (
    validate_date,
    validate_decimal,
    validate_purchase_order_status,
)


# TEST 1: Valid date
result, error = validate_date("2026-11-18", "order_date")

assert result == date(2026, 11, 18)
assert error is None

print("TEST 1 PASSED: Valid date")


# TEST 2: Invalid date
result, error = validate_date("invalid-date", "order_date")

assert result is None
assert error is not None

print("TEST 2 PASSED: Invalid date detected")


# TEST 3: Valid quantity
result, error = validate_decimal(
    "100.500",
    "ordered_quantity",
    Decimal("0.001"),
)

assert result == Decimal("100.500")
assert error is None

print("TEST 3 PASSED: Valid quantity")


# TEST 4: Zero quantity
result, error = validate_decimal(
    "0",
    "ordered_quantity",
    Decimal("0.001"),
)

assert result is None
assert error is not None

print("TEST 4 PASSED: Zero quantity rejected")


# TEST 5: Valid unit price
result, error = validate_decimal(
    "82.50",
    "unit_price",
    Decimal("0.00"),
)

assert result == Decimal("82.50")
assert error is None

print("TEST 5 PASSED: Valid unit price")


# TEST 6: Negative price
result, error = validate_decimal(
    "-10",
    "unit_price",
    Decimal("0.00"),
)

assert result is None
assert error is not None

print("TEST 6 PASSED: Negative price rejected")


# TEST 7: Default status
result, error = validate_purchase_order_status(None)

assert result == "draft"
assert error is None

print("TEST 7 PASSED: Default status")


# TEST 8: Valid status
result, error = validate_purchase_order_status("confirmed")

assert result == "confirmed"
assert error is None

print("TEST 8 PASSED: Valid status")


# TEST 9: Receiving status must be rejected
result, error = validate_purchase_order_status("received")

assert result is None
assert error is not None

print("TEST 9 PASSED: Receiving status rejected")


print("\nAll validation tests passed!")
