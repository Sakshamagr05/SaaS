import pandas as pd

purchase_orders = pd.DataFrame({
    "PO Number": ["PO-001", "PO-002"],
    "Vendor": ["ABC Steel", "XYZ Metals"],
    "Order Date": ["2026-12-01", "2026-12-02"]
})

po_items = pd.DataFrame({
    "PO Number": ["PO-001", "PO-001", "PO-002"],
    "Material": ["Steel", "Copper", "Aluminium"],
    "Quantity": [50, 30, 20]
})

with pd.ExcelWriter("tests/sample_workbook.xlsx") as writer:
    purchase_orders.to_excel(
        writer, sheet_name="Purchase Orders", index=False
    )

    po_items.to_excel(
        writer, sheet_name="PO Items", index=False
    )

print("Excel test workbook created!")