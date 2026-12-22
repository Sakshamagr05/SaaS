
from langgraph.graph import StateGraph, END

from graph.state import MappingAgentState
from graph.mapping_node import mapping_node
from graph.validation_node import validation_node
from graph.quality_node import quality_node
from graph.retry_node import retry_node
from graph.memory_node import mapping_memory_node
from graph.routers import (
    route_after_mapping,
    route_after_validation,
     route_after_quality,
)

from graph.decision_node import (
    mapping_complete_node,
    human_review_node,
)


def build_mapping_graph():

    workflow = StateGraph(MappingAgentState)

    # Register nodes.
    workflow.add_node("mapping", mapping_node)
    workflow.add_node("validation", validation_node)
    workflow.add_node("quality", quality_node)
    workflow.add_node("retry", retry_node)
    workflow.add_node("complete", mapping_complete_node)
    workflow.add_node("human_review", human_review_node)
    workflow.add_node("memory", mapping_memory_node)

    # Starting point.
    workflow.set_entry_point("memory")

    # Memory → AI Mapping.
    workflow.add_edge("memory", "mapping")

    # Route after mapping generation.
    workflow.add_conditional_edges(
        "mapping",
        route_after_mapping,
        {
            "validation": "validation",
            "end": END,
        },
    )

    # Route after validation.
    workflow.add_conditional_edges(
        "validation",
        route_after_validation,
        {
            "quality": "quality",
            "retry": "retry",
            "end": END,
        },
    )

    # Retry flow.
    workflow.add_edge("retry", "mapping")

    # Successful flow.
    workflow.add_conditional_edges(
    "quality",
    route_after_quality,
    {
        "complete": "complete",
        "needs_review": "human_review",
        "error": END,
    },
)

    workflow.add_edge("complete", END)
    workflow.add_edge("human_review", END)

    return workflow.compile()


mapping_graph = build_mapping_graph()
