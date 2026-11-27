
from openpyxl import Workbook

# Create workbook
workbook = Workbook()
sheet = workbook.active
sheet.title = "Purchase Orders"

# Excel headers
sheet.append([
    "PO No.",
    "Vendor",
    "Date",
    "Item",
    "Qty",
    "UOM",
    "Price",
])

# Fresh purchase order data
sheet.append([
    "IMP-004",
    "ABC Steel Traders",
    "2026-11-22",
    "Mild Steel Sheet",
    75,
    "kg",
    82.50,
])

sheet.append([
    "IMP-004",
    "ABC Steel Traders",
    "2026-11-22",
    "Mild Steel Sheet",
    25,
    "kg",
    82.50,
])

# Save workbook
workbook.save("success_import_test.xlsx")

print("Excel file created: success_import_test.xlsx")
