
from typing import Literal
from pydantic import BaseModel, Field


class TargetField(BaseModel):
    name: str
    data_type: str
    description: str
    required: bool = False
    nullable: bool = True
    is_foreign_key: bool = False
    related_entity: str | None = None
    default_value: str | None = None
    lookup_field: str | None = None
    lookup_return_field: str | None = None


class TargetEntity(BaseModel):
    entity_type: str
    table_name: str
    description: str
    fields: list[TargetField]


class EntityRelationship(BaseModel):
    parent_entity: str
    child_entity: str
    relationship_type: Literal[
        "one-to-one",
        "one-to-many",
        "many-to-one",
        "many-to-many"
    ]
    parent_key: str
    child_key: str


class TargetSchema(BaseModel):
    schema_name: str
    entities: list[TargetEntity]
    relationships: list[EntityRelationship] = Field(
        default_factory=list
    )
