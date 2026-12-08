
from typing import Optional

from sqlmodel import Field
from sqlalchemy import Column, JSON

from src.models.base import BaseModel


class ImportBatchError(BaseModel, table=True):
    __tablename__ = "import_batch_errors"

    import_batch_id: int = Field(
        foreign_key="import_batches.id",
        index=True,
    )

    # Legacy field: retained for existing Purchase Order imports.
    order_number: Optional[str] = Field(
        default=None,
        max_length=50,
    )

    # Generic identifier for any imported business record.
    record_identifier: Optional[str] = Field(
        default=None,
        max_length=255,
    )

    error_type: str = Field(
        max_length=50,
    )

    row_number: Optional[int] = None

    error_message: str

    error_details: Optional[dict] = Field(
        default=None,
        sa_column=Column(JSON, nullable=True),
    )
