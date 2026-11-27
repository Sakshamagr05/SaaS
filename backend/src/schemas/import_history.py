
from datetime import datetime

from sqlmodel import SQLModel, Field



class ImportBatchRead(SQLModel):
    id: int
    account_id: int
    file_id: int
    import_type: str
    status: str

    total_rows: int
    total_orders: int
    imported_count: int
    rejected_count: int

    started_at: datetime
    completed_at: datetime | None
    created_at: datetime


class ImportBatchListResponse(SQLModel):
    items: list[ImportBatchRead]

    total: int
    page: int
    page_size: int
    total_pages: int


class ImportBatchDetailResponse(ImportBatchRead):
    pass

class ImportBatchErrorRead(SQLModel):
    id: int
    import_batch_id: int
    order_number: str | None
    error_type: str
    row_number: int | None
    error_message: str
    error_details: dict | None
    created_at: datetime


class ImportBatchErrorsResponse(SQLModel):
    items: list[ImportBatchErrorRead]
    total: int