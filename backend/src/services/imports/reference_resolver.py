
from sqlalchemy import func
from sqlmodel import Session, select

from src.models.suppliers import Supplier
from src.models.materials import Material


def resolve_supplier(
    session: Session,
    account_id: int,
    supplier_name: str,
) -> Supplier | None:

    normalized_name = supplier_name.strip().lower()

    statement = select(Supplier).where(
        Supplier.account_id == account_id,
        func.lower(Supplier.supplier_name) == normalized_name,
    )

    return session.exec(statement).first()


def resolve_material(
    session: Session,
    account_id: int,
    material_name: str,
) -> Material | None:

    normalized_name = material_name.strip().lower()

    statement = select(Material).where(
        Material.account_id == account_id,
        func.lower(Material.material_name) == normalized_name,
    )

    return session.exec(statement).first()
