from uuid import uuid4

from models.approval_history import MappingApprovalHistory

history = MappingApprovalHistory(
    approval_id=uuid4(),
    action="mapping_updated",
    previous_version=1,
    new_version=2,
    actor_id=uuid4(),
    details={
        "reason": "Corrected supplier mapping"
    }
)

print("History ID:", history.id)
print("Approval ID:", history.approval_id)
print("Action:", history.action)
print("Previous Version:", history.previous_version)
print("New Version:", history.new_version)
print("Details:", history.details)