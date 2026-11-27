from pathlib import Path
from typing import Any

import pandas as pd
from fastapi import HTTPException


SUPPORTED_EXTENSIONS = {".csv", ".xlsx"}

MAX_FILE_SIZE_MB = 20
MAX_ROWS = 50000

class FileParser:

    @staticmethod
    def validate_file(file_path: str) -> Path:
        path = Path(file_path)

        if not path.exists() or not path.is_file():
            raise HTTPException(
                status_code=404,
                detail="File not found",
            )

        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail="Only CSV and XLSX files are supported",
            )

        file_size = path.stat().st_size
        max_size = MAX_FILE_SIZE_MB * 1024 * 1024

        if file_size == 0:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty",
            )

        if file_size > max_size:
            raise HTTPException(
                status_code=400,
                detail="File size exceeds the 20 MB limit",
            )

        return path

    @staticmethod
    def parse_file(
        file_path: str,
        sheet_name: str | int = 0,
    ) -> dict[str, Any]:

        path = FileParser.validate_file(file_path)

        try:
            if path.suffix.lower() == ".csv":
                dataframe = pd.read_csv(
                    path,
                    dtype=object,
                    keep_default_na=False,
                )

            else:
                dataframe = pd.read_excel(
                    path,
                    sheet_name=sheet_name,
                    dtype=object,
                    keep_default_na=False,
                    engine="openpyxl",
                )

            # Treat empty strings and whitespace-only cells as missing values
            dataframe = dataframe.replace(
                r"^\s*$",
                pd.NA,
                regex=True,
            )

            # Remove completely empty rows
            dataframe = dataframe.dropna(how="all")

            # Normalize column headers
            dataframe.columns = [
                str(column).strip()
                for column in dataframe.columns
            ]

            # Validate headers
            if len(dataframe.columns) == 0:
                raise ValueError("File contains no columns")

            if any(not column for column in dataframe.columns):
                raise ValueError("File contains an empty column header")

            if dataframe.columns.duplicated().any():
                raise ValueError("File contains duplicate column headers")

            if len(dataframe) > MAX_ROWS:
                raise HTTPException(
                    status_code=400,
                    detail="File contains more than 50,000 rows",
                )
            
            # Convert DataFrame rows into dictionaries
            rows = dataframe.to_dict(orient="records")

            return {
                "filename": path.name,
                "sheet_name": sheet_name if path.suffix.lower() == ".xlsx" else None,
                "columns": dataframe.columns.tolist(),
                "total_rows": len(rows),
                "rows": rows,
            }

        except HTTPException:
            raise

        except Exception as error:
            raise HTTPException(
                status_code=400,
                detail=f"Could not parse file: {str(error)}",
            ) from error

    
    @staticmethod
    def get_excel_sheets(file_path: str) -> list[str]:
        path = FileParser.validate_file(file_path)

        if path.suffix.lower() != ".xlsx":
            raise HTTPException(
                status_code=400,
                detail="Sheet selection is only available for Excel files",
            )

        try:
            # Context manager ensures the Excel file is closed
            with pd.ExcelFile(
                path,
                engine="openpyxl",
            ) as excel_file:

                return list(excel_file.sheet_names)

        except Exception as error:
            raise HTTPException(
                status_code=400,
                detail=f"Could not read Excel sheets: {str(error)}",
            ) from error
