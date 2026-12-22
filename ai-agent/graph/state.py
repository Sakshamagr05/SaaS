
from typing import TypedDict, Any, NotRequired
from uuid import UUID

from schemas.mapping import MappingResult
from schemas.target_schema import TargetSchema


class MappingAgentState(TypedDict):

    # Input data
    file_profile: dict
    target_schema: TargetSchema
    account_id: NotRequired[UUID]

    # Mapping memory
    mapping_suggestions: NotRequired[list[dict[str, Any]]]

    # AI mapping result
    mapping_result: MappingResult | None

    # Validation
    validation_errors: list[str]
    is_valid: bool

    # Quality analysis
    quality_report: dict

    # Workflow control
    retry_count: int
    max_retries: int

    # Error handling
    error: str | None

    # Final status
    status: str
