
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import Column, JSON, String, Text
from sqlmodel import Field, SQLModel
from uuid6 import uuid7


def utc_now():
    return datetime.now(timezone.utc)


class MappingApprovalHistory(SQLModel, table=True):
    __tablename__ = "mapping_approval_history"

    id: UUID = Field(
        default_factory=uuid7,
        primary_key=True,
    )

    approval_id: UUID = Field(
        foreign_key="mapping_approvals.id",
        index=True,
        nullable=False,
    )

    action: str = Field(
        sa_column=Column(String(30), nullable=False),
    )

    previous_version: int | None = Field(
        default=None,
        nullable=True,
    )

    new_version: int | None = Field(
        default=None,
        nullable=True,
    )

    actor_id: UUID | None = Field(
        default=None,
        nullable=True,
    )

    details: str = Field(
        default="",
        sa_column=Column(Text, nullable=False),
    )

    created_at: datetime = Field(
        default_factory=utc_now,
        nullable=False,
    )
