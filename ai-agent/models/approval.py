
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import Column, JSON, String, DateTime
from sqlmodel import Field, SQLModel
from uuid6 import uuid7


def utc_now():
    return datetime.now(timezone.utc)


class MappingApproval(SQLModel, table=True):
    __tablename__ = "mapping_approvals"

    id: UUID = Field(
        default_factory=uuid7,
        primary_key=True,
    )

    account_id: UUID = Field(
        index=True,
        nullable=False,
    )

    import_batch_id: UUID = Field(
        index=True,
        nullable=False,
    )

    approval_status: str = Field(
        default="pending_review",
        sa_column=Column(
            String(30),
            nullable=False,
            default="pending_review",
        ),
    )

    current_version: int = Field(
        default=1,
        nullable=False,
    )

    approved_version: int | None = Field(
        default=None,
        nullable=True,
    )

    file_profile: dict = Field(
        sa_column=Column(JSON, nullable=False),
    )

    created_at: datetime = Field(
        default_factory=utc_now,
        nullable=False,
    )

    updated_at: datetime = Field(
        default_factory=utc_now,
        nullable=False,
    )

    approved_at: datetime | None = Field(
        default=None,
        sa_type=DateTime(timezone=True),
        nullable=True,
    )

    rejected_at: datetime | None = Field(
        default=None,
        sa_type=DateTime(timezone=True),
        nullable=True,
    )