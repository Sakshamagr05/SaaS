
from uuid import uuid4

from schemas.approval import (
    ApprovalStatus,
    ApprovalAction,
    MappingApprovalCreate,
    MappingApprovalUpdate,
    MappingApprovalRead,
    MappingApprovalHistory,
)

from schemas.mapping import MappingResult


def test_approval_status():
    assert ApprovalStatus.PENDING_REVIEW.value == "pending_review"
    assert ApprovalStatus.APPROVED.value == "approved"
    assert ApprovalStatus.REJECTED.value == "rejected"


def test_approval_action():
    assert ApprovalAction.CREATED.value == "created"
    assert ApprovalAction.MAPPING_UPDATED.value == "mapping_updated"
    assert ApprovalAction.APPROVED.value == "approved"
    assert ApprovalAction.REJECTED.value == "rejected"


def test_mapping_approval_create():
    mapping = MappingResult(
        entity_mappings=[],
        relationship_mappings=[],
        notes=[],
    )

    approval = MappingApprovalCreate(
        import_batch_id=uuid4(),
        mapping_result=mapping,
        file_profile={},
    )

    assert approval.mapping_result == mapping
    assert approval.quality_report == {}


def test_mapping_approval_update():
    mapping = MappingResult(
        entity_mappings=[],
        relationship_mappings=[],
        notes=[],
    )

    update = MappingApprovalUpdate(
        mapping_result=mapping,
    )

    assert update.mapping_result == mapping


def test_mapping_approval_read():
    mapping = MappingResult(
        entity_mappings=[],
        relationship_mappings=[],
        notes=[],
    )

    approval = MappingApprovalRead(
        import_batch_id=uuid4(),
        original_mapping=mapping,
        current_mapping=mapping,
        file_profile={}
    )

    assert approval.approval_status == ApprovalStatus.PENDING_REVIEW
    assert approval.mapping_version == 1
    assert approval.approved_version is None
    assert approval.approved_at is None


def test_mapping_approval_history():
    approval_id = uuid4()

    history = MappingApprovalHistory(
        approval_id=approval_id,
        action=ApprovalAction.CREATED,
        new_version=1,
        details="AI mapping generated",
    )

    assert history.action == ApprovalAction.CREATED
    assert history.new_version == 1


if __name__ == "__main__":
    test_approval_status()
    test_approval_action()
    test_mapping_approval_create()
    test_mapping_approval_update()
    test_mapping_approval_read()
    test_mapping_approval_history()

    print("All approval schema tests passed!")
