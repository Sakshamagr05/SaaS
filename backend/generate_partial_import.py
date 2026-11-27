
from openpyxl import Workbook

workbook = Workbook()
sheet = workbook.active
sheet.title = "Purchase Orders"

sheet.append([
    "PO No.",
    "Vendor",
    "Date",
    "Item",
    "Qty",
    "UOM",
    "Price",
])

# Existing order - should be rejected
sheet.append([
    "IMP-004",
    "ABC Steel Traders",
    "2026-11-22",
    "Mild Steel Sheet",
    50,
    "kg",
    82.50,
])

# New order - should be imported
sheet.append([
    "IMP-005",
    "ABC Steel Traders",
    "2026-11-22",
    "Mild Steel Sheet",
    120,
    "kg",
    85.00,
])

workbook.save("partial_import_test.xlsx")

print("partial_import_test.xlsx created successfully!")
