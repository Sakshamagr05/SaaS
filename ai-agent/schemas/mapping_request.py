
from uuid import UUID

from pydantic import BaseModel, Field


class MappingGenerateRequest(BaseModel):
    """
    Request to generate an AI-based column mapping.
    """

    account_id: UUID

    target_entity: str = Field(
        min_length=1,
        description="Target entity to map, e.g. purchase_order",
    )

    file_profile: dict = Field(
        description="Profile of the uploaded file",
    )

    max_retries: int = Field(
        default=2,
        ge=0,
        le=5,
    )
