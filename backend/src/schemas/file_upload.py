
from sqlmodel import SQLModel, Field


class FileUploadRequest(SQLModel):
    filename: str = Field(
        min_length=1,
        max_length=255
    )

    content_type: str = Field(
        min_length=1,
        max_length=100
    )


class FileUploadResponse(SQLModel):
    file_id: int
    filename: str
    storage_key: str
    upload_url: str
    expires_in: int


class FileUploadCompleteResponse(SQLModel):
    file_id: int
    filename: str
    storage_key: str
    content_type: str
    file_size: int
    status: str

