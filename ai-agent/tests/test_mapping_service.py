
import json

from services.mapping_service import MappingService
from services.profiling_service import FileProfilingService
from services.schema_provider import SchemaProvider
from services.mapping_validation_service import MappingValidationService


# 1. Profile the uploaded sample file.
file_profile = FileProfilingService.profile_file(
    "tests/sample_data.csv"
)

# 2. Get the available procurement target schema.
target_schema = SchemaProvider.get_procurement_schema()

# 3. Generate mapping using Groq.
print("Generating AI mapping...")

mapping_result = MappingService.generate_mapping(
    file_profile=file_profile,
    target_schema=target_schema,
)

print("\n========== AI MAPPING RESULT ==========")

print(
    json.dumps(
        mapping_result.model_dump(),
        indent=4,
        default=str,
    )
)

# 4. Validate the AI-generated mapping.
print("\n========== VALIDATION RESULT ==========")

errors = MappingValidationService.validate_all(
    mapping_result=mapping_result,
    target_schema=target_schema,
    file_profile=file_profile,
)

if errors:
    print("Validation errors found:")

    for error in errors:
        print("-", error)
else:
    print("All mapping validations passed!")
