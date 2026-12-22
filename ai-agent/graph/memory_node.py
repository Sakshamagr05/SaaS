
from decimal import Decimal

from sqlmodel import Session

from database import engine
from graph.state import MappingAgentState
from services.mapping_memory_service import MappingMemoryService


def mapping_memory_node(state: MappingAgentState) -> dict:
    """
    Retrieve account-specific approved mapping suggestions
    before the AI mapping node executes.
    """

    try:
        account_id = state.get("account_id")

        # Memory is optional. Continue normally if no account is supplied.
        if account_id is None:
            print("Mapping Memory Node: No account_id provided. Skipping.")
            return {
                "mapping_suggestions": [],
            }

        file_profile = state["file_profile"]
        target_schema = state["target_schema"]

        # Use the same source_entity convention used when saving memory.
        source_entity = file_profile.get("sheet_name") or "default"

        # Extract source column names from the file profile.
        source_columns = [
            column["column_name"]
            for column in file_profile.get("columns", [])
            if column.get("column_name")
        ]

        if not source_columns:
            print("Mapping Memory Node: No source columns found.")
            return {
                "mapping_suggestions": [],
            }

        mapping_suggestions = []

        with Session(engine) as session:

            # Retrieve suggestions separately for each target entity.
            for entity in target_schema.entities:

                memories = MappingMemoryService.get_mapping_suggestions(
                    session=session,
                    account_id=account_id,
                    source_entity=source_entity,
                    target_entity=entity.entity_type,
                    source_columns=source_columns,
                    min_confidence=Decimal("0.700"),
                )

                for memory in memories:
                    mapping_suggestions.append({
                        "memory_id": str(memory.id),
                        "source_entity": memory.source_entity,
                        "target_entity": memory.target_entity,
                        "source_column": memory.source_column,
                        "target_field": memory.target_field,
                        "mapping_type": memory.mapping_type,
                        "mapping_config": memory.mapping_config,
                        "confidence": float(memory.confidence),
                        "usage_count": memory.usage_count,
                    })

        print(
            f"Mapping Memory Node: Retrieved "
            f"{len(mapping_suggestions)} suggestions."
        )

        return {
            "mapping_suggestions": mapping_suggestions,
        }

    except Exception as exc:
        print(f"Mapping Memory Node Error: {exc}")

        # Memory failure should not stop normal AI mapping.
        return {
            "mapping_suggestions": [],
        }
