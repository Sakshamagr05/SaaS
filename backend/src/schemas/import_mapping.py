
from sqlmodel import SQLModel, Field


class ColumnMappingRequest(SQLModel):
    """Request containing uploaded spreadsheet column names."""

    columns: list[str] = Field(min_length=1)


class ColumnMappingDetail(SQLModel):
    """Details of an automatically suggested mapping."""

    field: str
    matched_alias: str
    confidence: float
    match_type: str


class ColumnMappingSuggestionResponse(SQLModel):
    """Response containing automatic mapping suggestions."""

    suggested_mapping: dict[str, str]
    mapping_details: dict[str, ColumnMappingDetail]

    unmatched_columns: list[str]
    ambiguous_columns: list[str]
    missing_required_fields: list[str]

    is_valid: bool


class ManualColumnMappingRequest(SQLModel):
    """Mapping selected or corrected by the user."""

    columns: list[str] = Field(min_length=1)
    mapping: dict[str, str]


class ManualColumnMappingResponse(SQLModel):
    """Result of manual mapping validation."""

    is_valid: bool
    mapping: dict[str, str]
    missing_required_fields: list[str]
    errors: list[str]
