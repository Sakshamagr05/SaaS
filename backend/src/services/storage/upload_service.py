
import uuid

from fastapi import HTTPException
from sqlmodel import Session

from src.models.uploaded_files import UploadedFile
from src.services.storage.s3_storage import S3Storage


ALLOWED_FILES = {
    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    ".csv": "text/csv",
}


def create_upload_request(
    session: Session,
    account_id: int,
    filename: str,
    content_type: str,
    uploaded_by: int | None = None,
):
    # 1. Validate file extension and MIME type
    extension = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

    if extension not in ALLOWED_FILES:
        raise HTTPException(
            status_code=400,
            detail="Only XLSX and CSV files are supported."
        )

    if content_type != ALLOWED_FILES[extension]:
        raise HTTPException(
            status_code=400,
            detail="File extension and content type do not match."
        )

    # 2. Generate a unique S3 storage key
    storage_key = (
        f"accounts/{account_id}/uploads/{uuid.uuid4()}{extension}"
    )

    # 3. Generate presigned URL
    storage = S3Storage()

    upload_url = storage.generate_upload_url(
        storage_key=storage_key,
        content_type=content_type,
    )

    # 4. Save file metadata in MySQL
    uploaded_file = UploadedFile(
        account_id=account_id,
        filename=filename,
        storage_key=storage_key,
        content_type=content_type,
        uploaded_by=uploaded_by,
    )

    try:
        session.add(uploaded_file)
        session.commit()
        session.refresh(uploaded_file)

    except Exception:
        session.rollback()
        raise

    return {
        "file_id": uploaded_file.id,
        "filename": uploaded_file.filename,
        "storage_key": uploaded_file.storage_key,
        "upload_url": upload_url,
        "expires_in": 900,
    }


def complete_upload(
    session: Session,
    account_id: int,
    file_id: int,
):
    # 1. Find file belonging to this account
    uploaded_file = session.get(UploadedFile, file_id)

    if uploaded_file is None or uploaded_file.account_id != account_id:
        raise HTTPException(
            status_code=404,
            detail="Uploaded file not found",
        )

    # 2. Verify file exists in S3
    storage = S3Storage()

    metadata = storage.get_file_metadata(
        uploaded_file.storage_key
    )

    if metadata is None:
        raise HTTPException(
            status_code=400,
            detail="File has not been uploaded to S3 yet",
        )

    # 3. Verify content type
    if metadata["content_type"] != uploaded_file.content_type:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file content type does not match",
        )

    # 4. Update actual file size
    uploaded_file.file_size = metadata["file_size"]

    try:
        session.add(uploaded_file)
        session.commit()
        session.refresh(uploaded_file)

    except Exception:
        session.rollback()
        raise

    return uploaded_file
