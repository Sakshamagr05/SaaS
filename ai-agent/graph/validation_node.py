
from graph.state import MappingAgentState
from services.mapping_validation_service import MappingValidationService


def validation_node(state: MappingAgentState) -> dict:

    print("Validation Node: Started")

    mapping_result = state.get("mapping_result")

    # Stop validation if mapping generation failed.
    if mapping_result is None:
        return {
            "validation_errors": [
                "Mapping generation did not produce a result."
            ],
            "is_valid": False,
            "status": "validation_failed",
        }

    try:
        errors = MappingValidationService.validate_all(
            mapping_result=mapping_result,
            target_schema=state["target_schema"],
            file_profile=state["file_profile"],
        )

        if errors:
            print("Validation Node: Validation failed")

            return {
                "validation_errors": errors,
                "is_valid": False,
                "status": "validation_failed",
            }

        print("Validation Node: Validation successful")

        return {
            "validation_errors": [],
            "is_valid": True,
            "status": "validation_passed",
        }

    except Exception as exc:

        print(f"Validation Node Error: {exc}")

        return {
            "validation_errors": [str(exc)],
            "is_valid": False,
            "status": "validation_failed",
        }
