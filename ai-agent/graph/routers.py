
from graph.state import MappingAgentState


def route_after_mapping(
    state: MappingAgentState,
) -> str:

    if (
        state.get("mapping_result") is None
        or state.get("error") is not None
    ):
        return "end"

    return "validation"


def route_after_validation(
    state: MappingAgentState,
) -> str:

    # Continue if validation succeeds.
    if state.get("is_valid", False):
        return "quality"

    retry_count = state.get("retry_count", 0)
    max_retries = state.get("max_retries", 2)

    # Retry if attempts are available.
    if retry_count < max_retries:
        return "retry"

    # Stop if maximum retries are exhausted.
    return "end"

def route_after_quality(state: MappingAgentState) -> str:
    if state.get("status") == "quality_analysis_failed":
        return "error"

    quality_report = state.get("quality_report", {})

    if quality_report.get("is_complete", False):
        return "complete"

    return "needs_review"