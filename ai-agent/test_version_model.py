from uuid import uuid4

from models.mapping_version import MappingVersion

version = MappingVersion(
    approval_id=uuid4(),
    version_number=1,
    mapping_data={
        "entity": "purchase_order",
        "fields": []
    },
    quality_report={
        "status": "complete",
        "confidence": 0.95
    }
)

print("Version ID:", version.id)
print("Approval ID:", version.approval_id)
print("Version:", version.version_number)
print("Mapping:", version.mapping_data)