
from datetime import datetime, timezone
from typing import Optional

from sqlmodel import Field

from src.models.base import BaseModel


class ImportBatch(BaseModel, table=True):
    __tablename__ = "import_batches"

    account_id: int = Field(
        foreign_key="account.id",
        index=True,
    )

    file_id: int = Field(
        foreign_key="uploaded_files.id",
        index=True,
    )

    uploaded_by: Optional[int] = Field(
        default=None,
        foreign_key="user_details.id",
    )

    import_type: str = Field(
        default="purchase_orders",
        max_length=50,
    )

    status: str = Field(
        default="processing",
        max_length=30,
        index=True,
    )

    total_rows: int = Field(default=0)

    # Legacy field: temporarily retained for PO compatibility.
    total_orders: int = Field(default=0)

    # Generic count of imported business records.
    total_records: int = Field(default=0)

    imported_count: int = Field(default=0)
    rejected_count: int = Field(default=0)

    started_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    completed_at: datetime | None = None
