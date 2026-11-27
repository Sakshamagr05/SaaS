
import os
import tempfile

from fastapi import HTTPException
from sqlmodel import Session

from src.models.uploaded_files import UploadedFile
from src.services.storage.s3_storage import S3Storage
from src.services.imports.parser import FileParser


def parse_uploaded_file(
    session: Session,
    account_id: int,
    file_id: int,
    sheet_name: str | int = 0,
):
    # 1. Find uploaded file
    uploaded_file = session.get(UploadedFile, file_id)

    if (
        uploaded_file is None
        or uploaded_file.account_id != account_id
    ):
        raise HTTPException(
            status_code=404,
            detail="Uploaded file not found",
        )

    # 2. Ensure upload is completed
    if uploaded_file.file_size is None:
        raise HTTPException(
            status_code=400,
            detail="File upload is not completed",
        )

    storage = S3Storage()

    # 3. Create temporary file
    suffix = os.path.splitext(uploaded_file.filename)[1].lower()

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=suffix,
            delete=False,
        ) as temp_file:
            temp_path = temp_file.name

        # 4. Download from S3
        storage.download_file(
            storage_key=uploaded_file.storage_key,
            destination_path=temp_path,
        )

        # 5. Parse file
        parsed_data = FileParser.parse_file(
            file_path=temp_path,
            sheet_name=sheet_name,
        )

        # 6. Return parsed result
        return {
            **parsed_data,
            "file_id": uploaded_file.id,
            "filename": uploaded_file.filename,
            
        }

    finally:
        # 7. Remove temporary file
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


def get_uploaded_file_sheets(
    session: Session,
    account_id: int,
    file_id: int,
):
    # 1. Find uploaded file
    uploaded_file = session.get(UploadedFile, file_id)

    if (
        uploaded_file is None
        or uploaded_file.account_id != account_id
    ):
        raise HTTPException(
            status_code=404,
            detail="Uploaded file not found",
        )

    # 2. Ensure upload is completed
    if uploaded_file.file_size is None:
        raise HTTPException(
            status_code=400,
            detail="File upload is not completed",
        )

    # 3. Check file format
    if not uploaded_file.filename.lower().endswith(".xlsx"):
        raise HTTPException(
            status_code=400,
            detail="Sheet selection is only available for Excel files",
        )

    storage = S3Storage()
    temp_path = None

    try:
        # 4. Create temporary file
        with tempfile.NamedTemporaryFile(
            suffix=".xlsx",
            delete=False,
        ) as temp_file:
            temp_path = temp_file.name

        # 5. Download from S3
        storage.download_file(
            storage_key=uploaded_file.storage_key,
            destination_path=temp_path,
        )

        # 6. Retrieve sheet names
        sheets = FileParser.get_excel_sheets(temp_path)

        return {
            "file_id": uploaded_file.id,
            "filename": uploaded_file.filename,
            "total_sheets": len(sheets),
            "sheets": sheets,
        }

    finally:
        # 7. Clean up temporary file
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
