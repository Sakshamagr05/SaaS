
from datetime import datetime, timezone
from typing import Optional

from sqlmodel import SQLModel, Field


class UploadedFile(SQLModel, table=True):
    __tablename__ = "uploaded_files"

    id: Optional[int] = Field(default=None, primary_key=True)

    account_id: int = Field(
        foreign_key="account"
        ".id",
        index=True
    )

    filename: str = Field(max_length=255)

    storage_key: str = Field(
        max_length=500,
        unique=True,
        index=True
    )

    content_type: str = Field(max_length=100)

    file_size: Optional[int] = None

    uploaded_by: Optional[int] = Field(
        default=None,
        foreign_key="user_details.id"
    )

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
