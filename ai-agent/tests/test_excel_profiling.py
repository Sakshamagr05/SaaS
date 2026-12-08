from services.profiling_service import FileProfilingService

file_path = "tests/sample_workbook.xlsx"

# List sheets
sheets = FileProfilingService.get_sheet_names(file_path)

print("Available sheets:", sheets)

# Profile Purchase Orders
result = FileProfilingService.profile_file(
    file_path,
    sheet_name="Purchase Orders"
)

print("\nPurchase Orders Profile:")
print(result)

# Profile PO Items
result = FileProfilingService.profile_file(
    file_path,
    sheet_name="PO Items"
)

print("\nPO Items Profile:")
print(result)

import pandas as pd

file_path = "tests/sample_workbook.xlsx"

excel = pd.ExcelFile(file_path)

for sheet in excel.sheet_names:
    print(f"\n--- {sheet} ---")
    print(pd.read_excel(file_path, sheet_name=sheet))

from services.profiling_service import FileProfilingService

file_path = "tests/sample_workbook.xlsx"

df = FileProfilingService.load_file(
    file_path,
    sheet_name="PO Items"
)

print("Direct loader result:")
print(df)
print("Columns:", df.columns.tolist())