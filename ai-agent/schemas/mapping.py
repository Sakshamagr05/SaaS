
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class SourceColumnRef(BaseModel):
    sheet_name: str | None = None
    column_id: str
    column_name: str
    column_position: int


class LookupRequirement(BaseModel):
    lookup_entity: str
    lookup_field: str
    lookup_return_field: str = "id"


class FieldMapping(BaseModel):
    source_column: SourceColumnRef

    target_entity: str
    target_field: str | None = None

    confidence: float = Field(ge=0.0, le=1.0)
    reasoning: str

    status: Literal[
        "mapped",
        "needs_review",
        "unmapped"
    ]

    lookup: LookupRequirement | None = None

    
    @model_validator(mode="after")
    def validate_mapping(self):

        if self.status == "unmapped":
            if self.target_field is not None:
                raise ValueError(
                    "Unmapped fields cannot have a target field"
                )

            if self.lookup is not None:
                raise ValueError(
                    "Unmapped fields cannot have lookup requirements"
                )

        else:
            if self.target_field is None:
                raise ValueError(
                    "Mapped fields must have a target field"
                )

        if self.lookup is not None:
            if not self.lookup.lookup_entity:
                raise ValueError("Lookup entity is required")

            if not self.lookup.lookup_field:
                raise ValueError("Lookup field is required")

            if not self.lookup.lookup_return_field:
                raise ValueError("Lookup return field is required")

        return self



class EntityMapping(BaseModel):
    source_sheet_name: str | None = None
    target_entity: str

    field_mappings: list[FieldMapping]

    unmapped_columns: list[SourceColumnRef] = Field(
        default_factory=list
    )


class RelationshipMapping(BaseModel):
    parent_entity: str
    child_entity: str

    parent_source_column: SourceColumnRef
    child_source_column: SourceColumnRef

    parent_key: str
    child_key: str

    confidence: float = Field(ge=0.0, le=1.0)
    reasoning: str


class MappingResult(BaseModel):
    entity_mappings: list[EntityMapping]

    relationship_mappings: list[RelationshipMapping] = Field(
        default_factory=list
    )

    notes: list[str] = Field(default_factory=list)
