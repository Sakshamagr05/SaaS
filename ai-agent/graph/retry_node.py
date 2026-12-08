
from graph.state import MappingAgentState


def retry_node(state: MappingAgentState) -> dict:

    retry_count = state.get("retry_count", 0) + 1

    print(
        f"Retry Node: Preparing retry "
        f"{retry_count}/{state.get('max_retries', 2)}"
    )

    return {
        "retry_count": retry_count,
        "status": "retrying",
    }
