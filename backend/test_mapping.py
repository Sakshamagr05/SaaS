
from src.services.imports.mapping_engine import suggest_column_mapping

from src.services.imports.mapping_engine import validate_column_mapping

# Test 1: Normal column names and aliases
columns = [
    "PO No.",
    "Vendor Name",
    "Date",
    "Item Name",
    "Qty",
    "UOM",
    "Price",
]

result = suggest_column_mapping(columns)

print("\nTEST 1: Normal Mapping")
print(result)

assert result["is_valid"] is True
assert result["suggested_mapping"]["PO No."] == "order_number"
assert result["suggested_mapping"]["Vendor Name"] == "supplier"
assert result["suggested_mapping"]["Qty"] == "ordered_quantity"


# Test 2: Unknown columns
columns = [
    "PO Number",
    "Supplier Name",
    "Order Date",
    "Product Code",
    "Quantity",
    "Unit",
    "Rate",
    "Extra Information",
]

result = suggest_column_mapping(columns)

print("\nTEST 2: Unmatched Columns")
print(result)

assert "Extra Information" in result["unmatched_columns"]
assert result["is_valid"] is False


# Test 3: Duplicate columns mapping to the same field
columns = [
    "PO Number",
    "PO No.",
    "Supplier",
    "Order Date",
    "Material",
    "Quantity",
    "Unit",
    "Price",
]

result = suggest_column_mapping(columns)

print("\nTEST 3: Duplicate Mapping")
print(result)

assert "PO No." in result["ambiguous_columns"]


print("\nAll mapping tests passed!")


# Test 4: Confidence scoring

columns = [
    "quantity",
    "PO-Number",
    "Vendor Name",
    "Item Name",
]

result = suggest_column_mapping(columns)

print("\nTEST 4: Confidence Scoring")
print(result["mapping_details"])

assert result["mapping_details"]["quantity"]["confidence"] == 1.0
assert result["mapping_details"]["quantity"]["match_type"] == "exact"

assert result["mapping_details"]["PO-Number"]["confidence"] == 0.95
assert result["mapping_details"]["PO-Number"]["match_type"] == "normalized"

print("Confidence scoring test passed!")

# Test 5: Valid manual mapping

columns = [
    "PO Reference",
    "Vendor",
    "Order Date",
    "Product Description",
    "Qty",
    "UOM",
    "Price",
]

manual_mapping = {
    "PO Reference": "order_number",
    "Vendor": "supplier",
    "Order Date": "order_date",
    "Product Description": "material",
    "Qty": "ordered_quantity",
    "UOM": "unit",
    "Price": "unit_price",
}

result = validate_column_mapping(columns, manual_mapping)

print("\nTEST 5: Valid Manual Mapping")
print(result)

assert result["is_valid"] is True
assert result["errors"] == []


# Test 6: Invalid manual mapping

invalid_mapping = {
    "PO Reference": "order_number",
    "Vendor": "supplier",
    "Qty": "ordered_quantity",
    "UOM": "unit",
    "Price": "unit_price",
}

result = validate_column_mapping(columns, invalid_mapping)

print("\nTEST 6: Missing Required Fields")
print(result)

assert result["is_valid"] is False
assert "order_date" in result["missing_required_fields"]
assert "material" in result["missing_required_fields"]


print("\nManual mapping tests passed!")
