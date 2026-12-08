from unittest.mock import patch

from graph.workflow import mapping_graph
from tests.test_mapping_retry import create_initial_state


def test_quality_analysis_failure():
    initial_state = create_initial_state()

    with patch(
        "graph.quality_node.MappingQualityService.analyze",
        side_effect=RuntimeError("Simulated quality analysis failure"),
    ):
        result = mapping_graph.invoke(initial_state)

    assert result["status"] == "quality_analysis_failed"

    print("Quality analysis failure handling: PASSED")

def test_mapping_generation_failure():
    initial_state = create_initial_state()

    with patch(
        "graph.mapping_node.MappingService.generate_mapping",
        side_effect=RuntimeError("Simulated Groq API failure"),
    ):
        result = mapping_graph.invoke(initial_state)

    assert result["status"] == "failed"
    assert result["mapping_result"] is None

    print("Mapping generation failure handling: PASSED")

if __name__ == "__main__":
    test_quality_analysis_failure()
    test_mapping_generation_failure()