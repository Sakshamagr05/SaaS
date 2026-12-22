
from graph.state import MappingAgentState
from services.mapping_service import MappingService


def mapping_node(state: MappingAgentState) -> dict:

    try:
        retry_count = state.get("retry_count", 0)

        print(
            f"AI Mapping Node: Started "
            f"(Attempt {retry_count + 1})"
        )

        previous_result = state.get("mapping_result")

        previous_mapping = (
            previous_result.model_dump()
            if previous_result is not None
            else None
        )

        validation_errors = state.get(
            "validation_errors", []
        )

        # Generate or correct the mapping.
        mapping_result = MappingService.generate_mapping(
            file_profile=state["file_profile"],
            target_schema=state["target_schema"],
            previous_mapping=previous_mapping,
            validation_errors=validation_errors,
            mapping_suggestions=state.get("mapping_suggestions", []),
        )

        print("AI Mapping Node: Mapping generated successfully")

        return {
            "mapping_result": mapping_result,
            "error": None,
            "status": "mapping_generated",
        }

    except Exception as exc:

        print(f"AI Mapping Node Error: {exc}")

        return {
            "mapping_result": None,
            "error": str(exc),
            "status": "failed",
        }
