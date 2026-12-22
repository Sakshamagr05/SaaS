
import pandas as pd
from pathlib import Path
from collections import Counter


class FileProfilingService:

    SUPPORTED_EXTENSIONS = {".xlsx", ".xls", ".csv"}

    @staticmethod
    def load_file(file_path: str, sheet_name: str | None = None):

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(
                f"File not found: {file_path}"
            )

        extension = path.suffix.lower()

        if extension not in FileProfilingService.SUPPORTED_EXTENSIONS:
            raise ValueError("Unsupported file format")

        if extension == ".csv":
            if sheet_name is not None:
                raise ValueError("CSV files do not support sheet selection")
            
            raw_df = pd.read_csv(
                path,
                header=None,
                skip_blank_lines=False,
            )
        else:
            available_sheets = FileProfilingService.get_sheet_names(file_path)

            if sheet_name is None:
                sheet_name = available_sheets[0]

            if sheet_name not in available_sheets:
                raise ValueError(
                    f"Sheet '{sheet_name}' not found. "
                    f"Available sheets: {available_sheets}"
                )
            
            raw_df = pd.read_excel(
                path,
                header=None,
                sheet_name=sheet_name
            )

        if raw_df.empty:
            raise ValueError("File is empty or has no header row")

        # Extract original headers without allowing Pandas
        # to automatically rename duplicate columns.
        headers = [
            "" if pd.isna(value) else str(value).strip()
            for value in raw_df.iloc[0].tolist()
        ]

        df = raw_df.iloc[1:].copy()
        df.columns = headers

        # Re-infer numeric columns after removing the header row.
        for i in range(len(df.columns)):
            series = df.iloc[:, i]

            numeric_series = pd.to_numeric(
                series,
                errors="coerce"
            )

            # Convert only when every non-empty value is numeric.
            if numeric_series.notna().sum() == series.notna().sum():
                df.isetitem(i, numeric_series)

        return df


    @staticmethod
    def detect_data_type(series: pd.Series) -> str:

        values = series.dropna()

        if values.empty:
            return "empty"

        if pd.api.types.is_bool_dtype(series):
            return "boolean"

        if pd.api.types.is_integer_dtype(series):
            return "integer"

        if pd.api.types.is_float_dtype(series):
            return "decimal"

        if pd.api.types.is_datetime64_any_dtype(series):
            return "date"

        # Check whether all values are valid dates.
        date_values = pd.to_datetime(
            values,
            errors="coerce",
            format="mixed"
        )

        if date_values.notna().all():
            return "date"

        # Check whether all values are numeric.
        numeric_values = pd.to_numeric(
            values,
            errors="coerce"
        )

        if numeric_values.notna().all():
            if (numeric_values % 1 == 0).all():
                return "integer"
            return "decimal"

        # Check whether the column contains mixed numeric and text values.
        if numeric_values.notna().any() and numeric_values.isna().any():
            return "mixed"

        return "string"


    @staticmethod
    def profile_file(file_path: str, sample_size: int = 5, sheet_name: str | None = None):

        df = FileProfilingService.load_file(file_path, sheet_name=sheet_name)

        original_total_rows = len(df)
        original_total_columns = len(df.columns)

        # Detect exact duplicate rows without removing them

        duplicate_rows_count = int(df.duplicated(keep="first").sum())

        duplicate_row_positions = [
            int(position)
            for position, is_duplicate in enumerate(
                df.duplicated(keep="first")
            )
            if is_duplicate
        ]

        # Identify empty rows
        empty_row_mask = df.isna().all(axis=1)
        empty_rows_removed = int(empty_row_mask.sum())

        df = df.dropna(axis=0, how="all")

        # Identify empty columns using positions
        empty_column_mask = df.isna().all(axis=0)

        empty_columns_removed = [
            {
                "column_name": str(df.columns[i]),
                "column_position": i,
                "column_id": f"column_{i}"
            }
            for i, is_empty in enumerate(empty_column_mask)
            if is_empty
        ]

        # Preserve original positions
        valid_positions = [
            i for i, is_empty in enumerate(empty_column_mask)
            if not is_empty
        ]

        df = df.iloc[:, valid_positions]

        # Count duplicate headers
        column_counts = Counter(df.columns)

        columns = []

        for current_position, source_position in enumerate(valid_positions):

            column_name = str(df.columns[current_position])

            # Access by position to avoid duplicate-name conflicts
            series = df.iloc[:, current_position]

            # Detect columns containing only one unique non-empty value.
            unique_count = int(series.nunique())

            is_constant = bool(
                unique_count == 1
                and series.notna().any()
            )


            constant_value = None

            if is_constant:
                constant_value = series.dropna().iloc[0]

                if hasattr(constant_value, "item"):
                    constant_value = constant_value.item()

            # Calculate missing-value statistics.
            missing_count = int(series.isna().sum())

            missing_percentage = (
                (missing_count / len(df)) * 100
                if len(df) > 0
                else 0
            )

            has_high_missingness = missing_percentage > 50

            quality_warnings = []

            if has_high_missingness:
                quality_warnings.append(
                    "More than 50% of values are missing in this column."
                )

            data_type = FileProfilingService.detect_data_type(series)

            invalid_values = []

            if data_type == "mixed":
                numeric_values = pd.to_numeric(
                    series,
                    errors="coerce"
                )

                for row_position, (value, numeric_value) in enumerate(
                    zip(series, numeric_values)
                ):
                    if pd.notna(value) and pd.isna(numeric_value):
                        if hasattr(value, "item"):
                            value = value.item()

                        invalid_values.append({
                            "value": value,
                            "row_position": row_position
                        })

            columns.append({
                "column_id": f"column_{source_position}",
                "column_name": column_name,
                "column_position": source_position,
                "data_type": data_type,
                "invalid_values": invalid_values,
                "null_count": int(series.isna().sum()),
                "non_null_count": int(series.notna().sum()),
                "unique_count": int(series.nunique()),
                "is_empty": bool(series.isna().all()),
                "is_duplicate_name": column_counts[column_name] > 1,
                "missing_count": missing_count,
                "missing_percentage": round(missing_percentage, 2),
                "has_high_missingness": has_high_missingness,
                "quality_warnings": quality_warnings,
                "unique_count": unique_count,
                "is_constant": is_constant,
                "constant_value": constant_value,
            })

        # Use unique column IDs as sample keys
        sample_rows = []

        for _, row in df.head(sample_size).iterrows():

            sample = {}

            for current_position, source_position in enumerate(valid_positions):

                value = row.iloc[current_position]

                if pd.isna(value):
                    value = None
                elif isinstance(value, pd.Timestamp):
                    value = value.isoformat()
                elif hasattr(value, "item"):
                    value = value.item()

                sample[f"column_{source_position}"] = value

            sample_rows.append(sample)

        return {
            "file_name": Path(file_path).name,
            "original_total_rows": original_total_rows,
            "original_total_columns": original_total_columns,
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "empty_rows_removed": empty_rows_removed,
            "empty_columns_removed": empty_columns_removed,
            "columns": columns,
            "sample_rows": sample_rows,
            "sheet_name": sheet_name,
            "duplicate_rows_count": duplicate_rows_count,
            "duplicate_row_positions": duplicate_row_positions,
        }


    @staticmethod
    def get_sheet_names(file_path: str) -> list[str]:
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        extension = path.suffix.lower()

        if extension not in {".xlsx", ".xls"}:
            raise ValueError("Sheet selection is only supported for Excel files")

        excel_file = pd.ExcelFile(path)

        return excel_file.sheet_names
