
from fastapi import APIRouter, HTTPException, status, Depends

from pydantic import BaseModel, Field
from sqlmodel import Session
from schemas.approval import (
    MappingApprovalCreate,
    MappingApprovalRead,
    MappingApprovalUpdate,
    MappingApprovalHistory
)

from database import get_session
from services.schema_provider import SchemaProvider
from services.approval_service import ApprovalService
from uuid import UUID

class MappingRejectionRequest(BaseModel):
    reason: str = Field(min_length=1, max_length=1000)

router = APIRouter(
    prefix="/approvals",
    tags=["Mapping Approvals"],
)

approval_service = ApprovalService()


@router.post("", response_model=MappingApprovalRead)
def create_approval(
    data: MappingApprovalCreate,
    session: Session = Depends(get_session),
):
    try:
        return approval_service.create_approval(
            session=session,
            data=data,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get(
    "/{approval_id}",
    response_model=MappingApprovalRead,
)
def get_approval(
    approval_id: UUID,
    session: Session = Depends(get_session),
):
    """
    Retrieve an approval record from the database.
    """

    try:
        return approval_service.get_approval(
            session=session,
            approval_id=approval_id,
        )

    except ValueError as exc:
        error_status = (
            status.HTTP_404_NOT_FOUND
            if str(exc) == "Mapping approval record not found."
            else status.HTTP_400_BAD_REQUEST
        )

        raise HTTPException(
            status_code=error_status,
            detail=str(exc),
        )


@router.patch(
    "/{approval_id}/mapping",
    response_model=MappingApprovalRead,
)
def update_approval_mapping(
    approval_id: UUID,
    data: MappingApprovalUpdate,
    session: Session = Depends(get_session),
):
    """
    Update the mapping and reset its approval status.
    """

    try:
        target_schema = SchemaProvider.get_procurement_schema()

        return approval_service.update_mapping(
            session=session,
            approval_id=approval_id,
            data=data,
            target_schema=target_schema,
        )

    except ValueError as exc:
        error_message = str(exc)

        error_status = (
            status.HTTP_404_NOT_FOUND
            if error_message == "Mapping approval record not found."
            else status.HTTP_400_BAD_REQUEST
        )

        raise HTTPException(
            status_code=error_status,
            detail=error_message,
        )

@router.post(
    "/{approval_id}/approve",
    response_model=MappingApprovalRead,
)
def approve_mapping(
    approval_id: UUID,
    session: Session = Depends(get_session),
):
    """
    Approve the current mapping version.
    """

    try:
        target_schema = SchemaProvider.get_procurement_schema()

        return approval_service.approve_mapping(
            session=session,
            approval_id=approval_id,
            target_schema=target_schema,
        )

    except ValueError as exc:
        error_message = str(exc)

        error_status = (
            status.HTTP_404_NOT_FOUND
            if error_message in (
                "Mapping approval record not found.",
                "Current mapping version not found.",
                "Original mapping version not found.",
            )
            else status.HTTP_400_BAD_REQUEST
        )

        raise HTTPException(
            status_code=error_status,
            detail=error_message,
        )



@router.post(
    "/{approval_id}/reject",
    response_model=MappingApprovalRead,
)
def reject_mapping(
    approval_id: UUID,
    data: MappingRejectionRequest,
    session: Session = Depends(get_session),
):
    try:
        return approval_service.reject_mapping(
            session=session,
            approval_id=approval_id,
            reason=data.reason,
        )

    except ValueError as e:
        message = str(e)

        if message in (
            "Mapping approval record not found.",
            "Current mapping version not found.",
            "Original mapping version not found.",
        ):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=message,
            )

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message,
        )




@router.get(
    "/{approval_id}/history",
    response_model=list[MappingApprovalHistory],
)
def get_approval_history(
    approval_id: UUID,
    session: Session = Depends(get_session),
):
    try:
        return approval_service.get_history(
            session=session,
            approval_id=approval_id,
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )



