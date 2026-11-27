
from datetime import datetime, timezone

from sqlmodel import Session

from src.models.import_batches import ImportBatch
from src.models.import_batch_errors import ImportBatchError


def create_import_batch(
    session: Session,
    account_id: int,
    file_id: int,
    total_rows: int = 0,
    total_orders: int = 0,
    uploaded_by: int | None = None,
):
    batch = ImportBatch(
        account_id=account_id,
        file_id=file_id,
        uploaded_by=uploaded_by,
        import_type="purchase_orders",
        status="processing",
        total_rows=total_rows,
        total_orders=total_orders,
        imported_count=0,
        rejected_count=0,
    )

    session.add(batch)
    session.commit()
    session.refresh(batch)

    return batch


def complete_import_batch(
    session: Session,
    batch_id: int,
    imported_count: int,
    rejected_count: int,
    total_rows: int | None = None,
    total_orders: int | None = None,
):
    batch = session.get(ImportBatch, batch_id)

    if not batch:
        raise ValueError("Import batch not found.")

    batch.imported_count = imported_count
    batch.rejected_count = rejected_count

    if total_rows is not None:
        batch.total_rows = total_rows

    if total_orders is not None:
        batch.total_orders = total_orders

    if imported_count > 0 and rejected_count > 0:
        batch.status = "partial_success"

    elif imported_count > 0:
        batch.status = "completed"

    else:
        batch.status = "failed"

    batch.completed_at = datetime.now(timezone.utc)

    session.add(batch)
    session.commit()
    session.refresh(batch)

    return batch


def save_import_errors(
    session: Session,
    batch_id: int,
    rejected_orders: list[dict],
):
    errors_to_save = []

    for order in rejected_orders:
        order_number = order.get("order_number")

        for error_group in order.get("errors", []):
            row_number = error_group.get("row_number")

            for message in error_group.get("errors", []):
                message_lower = message.lower()

                if "already exists" in message_lower:
                    error_type = "duplicate"

                elif (
                    "database" in message_lower
                    or "constraint" in message_lower
                ):
                    error_type = "database"

                else:
                    error_type = "validation"

                error = ImportBatchError(
                    import_batch_id=batch_id,
                    order_number=order_number,
                    error_type=error_type,
                    row_number=row_number,
                    error_message=message,
                    error_details=error_group,
                )

                errors_to_save.append(error)

    if errors_to_save:
        session.add_all(errors_to_save)
        session.commit()

    return errors_to_save
