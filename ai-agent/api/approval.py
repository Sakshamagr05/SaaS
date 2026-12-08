
from fastapi import APIRouter, HTTPException, status

from pydantic import BaseModel, Field
from schemas.approval import (
    MappingApprovalCreate,
    MappingApprovalRead,
    MappingApprovalUpdate,
    MappingApprovalHistory
)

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


@router.post(
    "",
    response_model=MappingApprovalRead,
    status_code=status.HTTP_201_CREATED,
)
def create_approval(data: MappingApprovalCreate):
    """
    Create an approval record for an AI-generated mapping.
    """

    try:
        return approval_service.create_approval(data)

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )

@router.get(
    "/{approval_id}",
    response_model=MappingApprovalRead,
)
def get_approval(approval_id: UUID):
    """
    Retrieve an approval record by ID.
    """

    try:
        return approval_service.get_approval(approval_id)

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.patch(
    "/{approval_id}/mapping",
    response_model=MappingApprovalRead,
)
def update_approval_mapping(
    approval_id: UUID,
    data: MappingApprovalUpdate,
):
    """
    Update the mapping and reset its approval status.
    """

    try:
        target_schema = SchemaProvider.get_procurement_schema()

        return approval_service.update_mapping(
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
def approve_mapping(approval_id: UUID):
    """
    Approve the current mapping version.
    """

    try:
        target_schema = SchemaProvider.get_procurement_schema()

        return approval_service.approve_mapping(
            approval_id=approval_id,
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
    "/{approval_id}/reject",
    response_model=MappingApprovalRead,
)
def reject_mapping(
    approval_id: UUID,
    data: MappingRejectionRequest,
):
    """
    Reject the current mapping version.
    """

    try:
        return approval_service.reject_mapping(
            approval_id=approval_id,
            reason=data.reason,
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


@router.get(
    "/{approval_id}/history",
    response_model=list[MappingApprovalHistory],
)
def get_approval_history(approval_id: UUID):
    """
    Retrieve the history of an approval record.
    """

    try:
        return approval_service.get_history(approval_id)

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


