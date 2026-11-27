
from sqlmodel import Session, select
from sqlalchemy import func

from src.models.import_batches import ImportBatch
from src.models.import_batch_errors import ImportBatchError

def get_import_history(
    session: Session,
    account_id: int,
    page: int = 1,
    page_size: int = 10,
    status: str | None = None,
):
    # 1. Base query with account isolation
    statement = select(ImportBatch).where(
        ImportBatch.account_id == account_id
    )

    count_statement = select(
        func.count(ImportBatch.id)
    ).where(
        ImportBatch.account_id == account_id
    )

    # 2. Apply optional status filter
    if status:
        statement = statement.where(
            ImportBatch.status == status
        )

        count_statement = count_statement.where(
            ImportBatch.status == status
        )

    # 3. Get total matching records
    total = session.exec(count_statement).one()

    # 4. Calculate pagination
    offset = (page - 1) * page_size

    # 5. Fetch import batches
    batches = session.exec(
        statement
        .order_by(ImportBatch.started_at.desc())
        .offset(offset)
        .limit(page_size)
    ).all()

    # 6. Calculate total pages
    total_pages = (
        (total + page_size - 1) // page_size
        if total > 0
        else 0
    )

    return {
        "items": batches,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
    }


def get_import_batch_detail(
    session: Session,
    account_id: int,
    batch_id: int,
):
    statement = select(ImportBatch).where(
        ImportBatch.id == batch_id,
        ImportBatch.account_id == account_id,
    )

    batch = session.exec(statement).first()

    return batch



def get_import_batch_errors(
    session: Session,
    batch_id: int,
):
    # 1. Fetch errors for this import batch
    statement = select(ImportBatchError).where(
        ImportBatchError.import_batch_id == batch_id
    )

    # 2. Count total errors
    count_statement = select(
        func.count(ImportBatchError.id)
    ).where(
        ImportBatchError.import_batch_id == batch_id
    )

    total = session.exec(count_statement).one()

    # 3. Fetch errors, newest first
    errors = session.exec(
        statement.order_by(ImportBatchError.id.desc())
    ).all()

    return {
        "items": errors,
        "total": total,
    }
