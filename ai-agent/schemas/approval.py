
from datetime import datetime, timezone
from enum import Enum
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, ConfigDict

from schemas.mapping import MappingResult


class ApprovalStatus(str, Enum):
    PENDING_REVIEW = "pending_review"
    APPROVED = "approved"
    REJECTED = "rejected"


class ApprovalAction(str, Enum):
    CREATED = "created"
    MAPPING_UPDATED = "mapping_updated"
    APPROVED = "approved"
    REJECTED = "rejected"


class MappingApprovalCreate(BaseModel):
    """
    Data required to create a mapping approval record.
    """
    account_id: UUID
    import_batch_id: UUID
    mapping_result: MappingResult
    file_profile: dict
    quality_report: dict = Field(default_factory=dict)


class MappingApprovalUpdate(BaseModel):
    """
    Data required when a user edits an existing mapping.
    """

    mapping_result: MappingResult


class MappingApprovalRead(BaseModel):
    """
    Complete mapping approval response.
    """

    id: UUID = Field(default_factory=uuid4)
    import_batch_id: UUID

    original_mapping: MappingResult
    current_mapping: MappingResult

    file_profile: dict

    quality_report: dict = Field(default_factory=dict)

    approval_status: ApprovalStatus = ApprovalStatus.PENDING_REVIEW

    mapping_version: int = 1
    approved_version: int | None = None

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    approved_at: datetime | None = None
    rejected_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class MappingApprovalHistory(BaseModel):
    """
    Represents one event in the approval history.
    """

    id: UUID = Field(default_factory=uuid4)
    approval_id: UUID

    action: ApprovalAction

    previous_version: int | None = None
    new_version: int

    actor_id: UUID | None = None
    details: str | None = None

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    model_config = ConfigDict(from_attributes=True)
