
import pandas as pd

from src.services.imports.parser import FileParser


# Create sample data
data = {
    "PO Number": ["PO-101", "PO-102", "", "PO-103"],
    "Supplier": ["ABC Steel", "XYZ Metals", "", "ABC Steel"],
    "Material": ["Mild Steel", "Copper", "", "Aluminium"],
    "Quantity": [100, 50, "", 200],
}

df = pd.DataFrame(data)

# Generate sample CSV
df.to_csv("sample_purchase_orders.csv", index=False)

# Generate sample Excel
df.to_excel("sample_purchase_orders.xlsx", index=False)


# Test CSV parser
csv_result = FileParser.parse_file(
    "sample_purchase_orders.csv"
)

print("\nCSV RESULT")
print("Columns:", csv_result["columns"])
print("Total rows:", csv_result["total_rows"])
print("First row:", csv_result["rows"][0])


# Test Excel parser
excel_result = FileParser.parse_file(
    "sample_purchase_orders.xlsx"
)

print("\nEXCEL RESULT")
print("Columns:", excel_result["columns"])
print("Total rows:", excel_result["total_rows"])
print("First row:", excel_result["rows"][0])

