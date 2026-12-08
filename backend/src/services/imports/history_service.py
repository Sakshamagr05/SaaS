
from datetime import datetime, timezone

from sqlmodel import Session, select

from src.models.import_batches import ImportBatch
from src.models.import_batch_errors import ImportBatchError


def create_import_batch(
    session: Session,
    account_id: int,
    file_id: int,
    total_rows: int = 0,
    total_orders: int | None = None,
    total_records: int | None = None,
    uploaded_by: int | None = None,
    import_type: str = "purchase_orders",
):
    # Prefer the generic count; fall back to the legacy PO count.
    record_count = (
        total_records
        if total_records is not None
        else total_orders if total_orders is not None else 0
    )

    batch = ImportBatch(
        account_id=account_id,
        file_id=file_id,
        uploaded_by=uploaded_by,
        import_type=import_type,
        status="processing",
        total_rows=total_rows,
        total_orders=total_orders if total_orders is not None else 0,
        total_records=record_count,
        imported_count=0,
        rejected_count=0,
    )

    session.add(batch)
    session.commit()
    session.refresh(batch)

    return batch


def complete_import_batch(
    session: Session,
    account_id: int,
    batch_id: int,
    imported_count: int,
    rejected_count: int,
    total_rows: int | None = None,
    total_orders: int | None = None,
    total_records: int | None = None,
):
    # Fetch batch with tenant isolation.
    statement = select(ImportBatch).where(
        ImportBatch.id == batch_id,
        ImportBatch.account_id == account_id,
    )

    batch = session.exec(statement).first()

    if not batch:
        raise ValueError("Import batch not found.")

    batch.imported_count = imported_count
    batch.rejected_count = rejected_count

    if total_rows is not None:
        batch.total_rows = total_rows

    if total_orders is not None:
        batch.total_orders = total_orders

        # Maintain generic count for legacy PO callers.
        if total_records is None:
            batch.total_records = total_orders

    if total_records is not None:
        batch.total_records = total_records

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
    account_id: int,
    batch_id: int,
    rejected_records: list[dict] | None = None,
    *,
    rejected_orders: list[dict] | None = None,
):
    # Support both generic records and legacy PO callers.
    records = (
        rejected_records
        if rejected_records is not None
        else rejected_orders or []
    )

    # Verify batch ownership before saving errors.
    batch_statement = select(ImportBatch).where(
        ImportBatch.id == batch_id,
        ImportBatch.account_id == account_id,
    )

    batch = session.exec(batch_statement).first()

    if not batch:
        raise ValueError("Import batch not found.")

    errors_to_save = []

    for record in records:
        record_identifier = (
            record.get("record_identifier")
            or record.get("order_number")
        )

        order_number = record.get("order_number")

        for error_group in record.get("errors", []):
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
                    record_identifier=record_identifier,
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
