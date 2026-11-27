from fastapi import APIRouter, Depends
from sqlmodel import Session

from src.database import get_session
from src.dependencies import get_account_or_404

from src.services.imports.mapping_engine import (
    suggest_column_mapping,
    validate_column_mapping,
)

from src.schemas.import_mapping import (
    ColumnMappingRequest,
    ColumnMappingSuggestionResponse,
    ManualColumnMappingRequest,
    ManualColumnMappingResponse,
)


router = APIRouter(
    prefix="/accounts/{account_id}/imports/purchase-orders/mapping",
    tags=["Purchase Order Import Mapping"],
)


@router.post(
    "/suggest",
    response_model=ColumnMappingSuggestionResponse,
)
def suggest_mapping(
    account_id: int,
    request: ColumnMappingRequest,
    session: Session = Depends(get_session),
):
    # Validate account
    get_account_or_404(account_id, session)

    # Generate automatic mapping suggestions
    result = suggest_column_mapping(request.columns)

    return result


@router.post(
    "/validate",
    response_model=ManualColumnMappingResponse,
)
def validate_mapping(
    account_id: int,
    request: ManualColumnMappingRequest,
    session: Session = Depends(get_session),
):
    # Validate account
    get_account_or_404(account_id, session)

    # Validate user-confirmed mappings
    result = validate_column_mapping(
        columns=request.columns,
        mapping=request.mapping,
    )

    return result
