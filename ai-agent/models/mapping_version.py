
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import Column, JSON, UniqueConstraint
from sqlmodel import Field, SQLModel
from uuid6 import uuid7


def utc_now():
    return datetime.now(timezone.utc)


class MappingVersion(SQLModel, table=True):
    __tablename__ = "mapping_versions"

    __table_args__ = (
        UniqueConstraint(
            "approval_id",
            "version_number",
            name="uq_approval_version",
        ),
    )

    id: UUID = Field(
        default_factory=uuid7,
        primary_key=True,
    )

    approval_id: UUID = Field(
        foreign_key="mapping_approvals.id",
        index=True,
        nullable=False,
    )

    version_number: int = Field(
        nullable=False,
    )

    mapping_data: dict = Field(
        sa_column=Column(JSON, nullable=False),
    )

    quality_report: dict = Field(
        sa_column=Column(JSON, nullable=False),
    )

    created_at: datetime = Field(
        default_factory=utc_now,
        nullable=False,
    )
