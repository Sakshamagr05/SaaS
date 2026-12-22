
import json

from graph.workflow import mapping_graph
from services.profiling_service import FileProfilingService
from services.schema_provider import SchemaProvider
from uuid import UUID
account_id = UUID("019b1234-5678-7abc-8def-123456789012")
# account_id = UUID("019b1234-5678-7abc-8def-123456789099")
# 1. Profile the source file.
file_profile = FileProfilingService.profile_file(
    "tests/sample_suppliers.xlsx",
    sheet_name="Suppliers",
)

# 2. Load the target schema.
target_schema = SchemaProvider.get_procurement_schema()

# 3. Prepare initial graph state.
initial_state = {
    "account_id": account_id,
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
    "mapping_suggestions": [],
    
}

# 4. Execute the LangGraph workflow.
print("\nStarting LangGraph workflow...\n")

result = mapping_graph.invoke(initial_state)

# 5. Display final results.
print("\n========== WORKFLOW RESULT ==========")

print("Status:", result["status"])
print("Valid:", result["is_valid"])

print("\nValidation errors:")
print(json.dumps(result["validation_errors"], indent=4))

print("\nQuality report:")
print(
    json.dumps(
        result["quality_report"],
        indent=4,
        default=str,
    )
)

print("\n========== MAPPING RESULT ==========")

if result["mapping_result"]:
    print(
        json.dumps(
            result["mapping_result"].model_dump(),
            indent=4,
            default=str,
        )
    )

print("\n========== FINAL STATUS ==========")

if (
    result["is_valid"]
    and result["quality_report"]
):
    print("LangGraph workflow executed successfully!")
else:
    print("Workflow completed with issues.")
