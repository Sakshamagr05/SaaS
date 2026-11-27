from sqlmodel import Session, select

from src.models.purchase_order import PurchaseOrder
from src.models.purchase_order_items import PurchaseOrderItem
from src.models.suppliers import Supplier
from src.models.materials import Material



def import_purchase_orders(
    session: Session,
    account_id: int,
    accepted_orders: list[dict],
):
    created_orders = []

    try:
        for order_data in accepted_orders:

            items = order_data["items"]

            if not items:
                raise ValueError(
                    f"Purchase order {order_data['order_number']} has no items."
                )

            first_item = items[0]

            # 1. Check duplicate purchase order
            existing_order = session.exec(
                select(PurchaseOrder).where(
                    PurchaseOrder.account_id == account_id,
                    PurchaseOrder.order_number == order_data["order_number"],
                )
            ).first()

            if existing_order:
                raise ValueError(
                    f"Purchase order {order_data['order_number']} already exists."
                )

            # 2. Validate supplier belongs to this account
            supplier = session.exec(
                select(Supplier).where(
                    Supplier.id == first_item["supplier_id"],
                    Supplier.account_id == account_id,
                )
            ).first()

            if not supplier:
                raise ValueError("Invalid supplier for this account.")

            # 3. Validate order-level fields are consistent
            order_fields = [
                "supplier_id",
                "order_date",
                "expected_delivery_date",
                "status",
                "notes",
            ]

            for item in items:
                for field in order_fields:
                    if item[field] != first_item[field]:
                        raise ValueError(
                            f"Inconsistent {field} in purchase order "
                            f"{order_data['order_number']}."
                        )

            # 4. Create purchase order
            purchase_order = PurchaseOrder(
                account_id=account_id,
                supplier_id=first_item["supplier_id"],
                order_number=order_data["order_number"],
                order_date=first_item["order_date"],
                expected_delivery_date=first_item["expected_delivery_date"],
                status=first_item["status"],
                notes=first_item["notes"],
            )

            session.add(purchase_order)
            session.flush()

            # 5. Create purchase order items
            for item_data in items:

                material = session.exec(
                    select(Material).where(
                        Material.id == item_data["material_id"],
                        Material.account_id == account_id,
                    )
                ).first()

                if not material:
                    raise ValueError(
                        f"Invalid material ID: {item_data['material_id']}"
                    )

                purchase_order_item = PurchaseOrderItem(
                    purchase_order_id=purchase_order.id,
                    material_id=material.id,
                    ordered_quantity=item_data["ordered_quantity"],
                    unit=item_data["unit"],
                    unit_price=item_data["unit_price"],
                )

                session.add(purchase_order_item)

            created_orders.append(purchase_order)

        # 6. Commit the entire import
        session.commit()

        return created_orders

    except Exception:
        session.rollback()
        raise
