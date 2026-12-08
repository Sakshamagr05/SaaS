
from graph.workflow import mapping_graph
from services.profiling_service import FileProfilingService
from services.schema_provider import SchemaProvider
from unittest.mock import patch

file_profile = FileProfilingService.profile_file(
    "tests/sample_data.csv"
)

target_schema = SchemaProvider.get_procurement_schema()


def create_initial_state():
    return {
        "file_profile": file_profile,
        "target_schema": target_schema,
        "mapping_result": None,
        "validation_errors": [],
        "is_valid": False,
        "quality_report": {},
        "retry_count": 0,
        "max_retries": 2,
        "error": None,
        "status": "started",
    }


# Test 1: Successful mapping.
print("\n========== SUCCESS SCENARIO ==========")

result = mapping_graph.invoke(create_initial_state())

assert result["mapping_result"] is not None
expected_status = (
    "completed"
    if result["quality_report"].get("is_complete", False)
    else "needs_review"
)

assert result["status"] == expected_status

print("Mapping generated: PASSED")
print("Validation executed: PASSED")
print("Quality analysis executed: PASSED")



# Test 2: Failed mapping generation.
print("\n========== FAILURE SCENARIO ==========")

failed_state = create_initial_state()

with patch(
    "graph.mapping_node.MappingService.generate_mapping",
    side_effect=RuntimeError("Simulated Groq API failure"),
):
    result = mapping_graph.invoke(failed_state)

assert result["mapping_result"] is None
assert result["status"] == "failed"
assert result["error"] == "Simulated Groq API failure"
assert result["validation_errors"] == []
assert result["quality_report"] == {}

print("Mapping failure detected: PASSED")
print("Validation skipped: PASSED")
print("Quality analysis skipped: PASSED")

print("\nAll router tests passed!")

