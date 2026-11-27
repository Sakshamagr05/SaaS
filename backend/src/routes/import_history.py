
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlmodel import Session

from src.database import get_session
from src.dependencies import get_account_or_404

from src.schemas.import_history import (
    ImportBatchListResponse,
    ImportBatchDetailResponse,
    ImportBatchErrorsResponse,
)

from src.services.imports.history_query_service import (
    get_import_history,
    get_import_batch_detail,
    get_import_batch_errors,
)



router = APIRouter(
    prefix="/accounts/{account_id}/imports",
    tags=["Import History"],
)


@router.get(
    "/",
    response_model=ImportBatchListResponse,
)
def list_import_history(
    account_id: int,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    status: str | None = Query(default=None),
    session: Session = Depends(get_session),
):
    # 1. Validate account
    get_account_or_404(account_id, session)

    # 2. Fetch import history
    history = get_import_history(
        session=session,
        account_id=account_id,
        page=page,
        page_size=page_size,
        status=status,
    )

    # 3. Return response
    return history


@router.get(
    "/{batch_id}",
    response_model=ImportBatchDetailResponse,
)
def get_import_history_detail(
    account_id: int,
    batch_id: int,
    session: Session = Depends(get_session),
):
    # 1. Validate account
    get_account_or_404(account_id, session)

    # 2. Fetch batch belonging to this account
    batch = get_import_batch_detail(
        session=session,
        account_id=account_id,
        batch_id=batch_id,
    )

    # 3. Handle missing batch
    if not batch:
        raise HTTPException(
            status_code=404,
            detail="Import batch not found.",
        )

    # 4. Return batch details
    return batch


@router.get(
    "/{batch_id}/errors",
    response_model=ImportBatchErrorsResponse,
)
def list_import_batch_errors(
    account_id: int,
    batch_id: int,
    session: Session = Depends(get_session),
):
    # 1. Validate account
    get_account_or_404(account_id, session)

    # 2. Verify batch belongs to this account
    batch = get_import_batch_detail(
        session=session,
        account_id=account_id,
        batch_id=batch_id,
    )

    if not batch:
        raise HTTPException(
            status_code=404,
            detail="Import batch not found.",
        )

    # 3. Fetch batch errors
    errors = get_import_batch_errors(
        session=session,
        batch_id=batch_id,
    )

    # 4. Return errors
    return errors
