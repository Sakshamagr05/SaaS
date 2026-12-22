
from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID

from sqlalchemy import Column, JSON, Numeric, String, UniqueConstraint
from sqlmodel import Field, SQLModel
from uuid6 import uuid7


def utc_now():
    return datetime.now(timezone.utc)


class MappingMemory(SQLModel, table=True):
    __tablename__ = "mapping_memory"

    __table_args__ = (
        UniqueConstraint(
            "account_id",
            "source_entity",
            "target_entity",
            "source_column",
            "target_field",
            name="uq_account_mapping_pattern",
        ),
    )

    id: UUID = Field(
        default_factory=uuid7,
        primary_key=True,
    )

    account_id: UUID = Field(
        index=True,
        nullable=False,
    )

    source_entity: str = Field(
        sa_column=Column(String(100), nullable=False),
    )

    target_entity: str = Field(
        sa_column=Column(String(100), nullable=False),
    )

    source_column: str = Field(
        sa_column=Column(String(255), nullable=False),
    )

    target_field: str = Field(
        sa_column=Column(String(255), nullable=False),
    )

    mapping_type: str = Field(
        sa_column=Column(String(30), nullable=False),
    )

    mapping_config: dict = Field(
        default_factory=dict,
        sa_column=Column(JSON, nullable=False),
    )

    confidence: Decimal = Field(
        default=Decimal("1.0"),
        sa_column=Column(Numeric(4, 3), nullable=False),
    )

    usage_count: int = Field(
        default=0,
        nullable=False,
    )

    last_used_at: datetime | None = Field(
        default=None,
        nullable=True,
    )

    created_at: datetime = Field(
        default_factory=utc_now,
        nullable=False,
    )
