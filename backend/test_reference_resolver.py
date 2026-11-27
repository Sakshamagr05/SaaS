
from sqlmodel import Session

from src.database import engine
from src.services.imports.reference_resolver import (
    resolve_supplier,
    resolve_material,
)


ACCOUNT_ID = 1


def test_reference_resolution():
    with Session(engine) as session:

        # Test 1: Resolve existing supplier
        supplier = resolve_supplier(
            session,
            ACCOUNT_ID,
            "ABC Steel Traders",
        )

        if supplier:
            print(
                "Supplier found:",
                supplier.supplier_name,
                "ID:",
                supplier.id,
            )
        else:
            print("Supplier not found: ABC Steel")

        # Test 2: Resolve existing material
        material = resolve_material(
            session,
            ACCOUNT_ID,
            "Mild Steel Sheet",
        )

        if material:
            print(
                "Material found:",
                material.material_name,
                "ID:",
                material.id,
            )
        else:
            print("Material not found: Mild Steel Sheet")

        # Test 3: Non-existing supplier
        missing_supplier = resolve_supplier(
            session,
            ACCOUNT_ID,
            "Non Existing Supplier",
        )

        assert missing_supplier is None

        # Test 4: Non-existing material
        missing_material = resolve_material(
            session,
            ACCOUNT_ID,
            "Non Existing Material",
        )

        assert missing_material is None

        print("\nAll reference resolver tests passed!")

        # Test 5: Supplier lookup with lowercase and whitespace
        supplier = resolve_supplier(
            session,
            ACCOUNT_ID,
            "  abc steel traders  ",
        )

        assert supplier is not None
        assert supplier.id == 7

        print("TEST 5 PASSED: Case-insensitive supplier lookup")


        # Test 6: Material lookup with lowercase and whitespace
        material = resolve_material(
            session,
            ACCOUNT_ID,
            "  mild steel sheet  ",
        )

        assert material is not None
        assert material.id == 1

        print("TEST 6 PASSED: Case-insensitive material lookup")


if __name__ == "__main__":
    test_reference_resolution()
