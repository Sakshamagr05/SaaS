from graph.state import MappingAgentState


def mapping_complete_node(state: MappingAgentState) -> dict:
    print("Decision Node: Mapping is complete")

    return {
        "status": "completed"
    }


def human_review_node(state: MappingAgentState) -> dict:
    print("Decision Node: Human review required")

    return {
        "status": "needs_review"
    }