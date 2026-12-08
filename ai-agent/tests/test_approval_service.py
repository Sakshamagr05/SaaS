
from uuid import uuid4

from schemas.approval import (
    ApprovalStatus,
    MappingApprovalCreate,
    MappingApprovalUpdate,
)
from schemas.mapping import (
    MappingResult,
    EntityMapping,
    FieldMapping,
    SourceColumnRef,
)
from services.approval_service import ApprovalService
from services.schema_provider import SchemaProvider


def build_purchase_order_context():
    """Reusable valid purchase-order mapping and source profile."""

    target_schema = SchemaProvider.get_procurement_schema()

    file_profile = {
        "file_name": "purchase_orders.xlsx",
        "sheet_name": "Purchase Orders",
        "columns": [
            {
                "column_id": "column_0",
                "column_name": "PO Number",
                "column_position": 0,
                "data_type": "string",
            },
            {
                "column_id": "column_1",
                "column_name": "Supplier Name",
                "column_position": 1,
                "data_type": "string",
            },
            {
                "column_id": "column_2",
                "column_name": "Order Date",
                "column_position": 2,
                "data_type": "date",
            },
        ],
        "sample_rows": [],
    }

    mapping = MappingResult(
        entity_mappings=[
            EntityMapping(
                source_sheet_name="Purchase Orders",
                target_entity="purchase_order",
                field_mappings=[
                    FieldMapping(
                        source_column=SourceColumnRef(
                            sheet_name="Purchase Orders",
                            column_id="column_0",
                            column_name="PO Number",
                            column_position=0,
                        ),
                        target_entity="purchase_order",
                        target_field="order_number",
                        confidence=0.99,
                        reasoning="Purchase order number.",
                        status="mapped",
                    ),
                    FieldMapping(
                        source_column=SourceColumnRef(
                            sheet_name="Purchase Orders",
                            column_id="column_1",
                            column_name="Supplier Name",
                            column_position=1,
                        ),
                        target_entity="purchase_order",
                        target_field="supplier_id",
                        confidence=0.98,
                        reasoning="Supplier name lookup.",
                        status="mapped",
                        lookup={
                            "lookup_entity": "supplier",
                            "lookup_field": "supplier_name",
                            "lookup_return_field": "id",
                        },
                    ),
                    FieldMapping(
                        source_column=SourceColumnRef(
                            sheet_name="Purchase Orders",
                            column_id="column_2",
                            column_name="Order Date",
                            column_position=2,
                        ),
                        target_entity="purchase_order",
                        target_field="order_date",
                        confidence=0.95,
                        reasoning="Purchase order date.",
                        status="mapped",
                    ),
                ],
                unmapped_columns=[],
            )
        ],
        relationship_mappings=[],
        notes=[],
    )

    return target_schema, file_profile, mapping


def create_test_approval(service, mapping, file_profile=None):
    return service.create_approval(
        MappingApprovalCreate(
            import_batch_id=uuid4(),
            mapping_result=mapping,
            file_profile=file_profile or {},
        )
    )


def test_create_approval():
    service = ApprovalService()

    mapping = MappingResult(
        entity_mappings=[],
        relationship_mappings=[],
        notes=["Test AI mapping"],
    )

    approval = create_test_approval(service, mapping)

    assert approval.approval_status == ApprovalStatus.PENDING_REVIEW
    assert approval.mapping_version == 1
    assert approval.approved_version is None
    assert approval.original_mapping == mapping
    assert approval.current_mapping == mapping
    assert approval.id is not None

    history = service.get_history(approval.id)

    assert len(history) == 1
    assert history[0].action.value == "created"

    print("Approval creation test passed!")


def test_update_mapping_resets_approval():
    service = ApprovalService()

    target_schema, file_profile, mapping = (
        build_purchase_order_context()
    )

    approval = create_test_approval(service, mapping, file_profile)

    # First user edit.
    updated_mapping = mapping.model_copy(deep=True)

    updated_mapping.entity_mappings[0].field_mappings[0].reasoning = (
        "User reviewed and confirmed the purchase order number."
    )

    updated_approval = service.update_mapping(
        approval_id=approval.id,
        data=MappingApprovalUpdate(
            mapping_result=updated_mapping
        ),
        target_schema=target_schema,
    )

    assert updated_approval.mapping_version == 2
    assert updated_approval.approval_status == ApprovalStatus.PENDING_REVIEW
    assert updated_approval.approved_version is None

    assert (
        updated_approval.original_mapping
        .entity_mappings[0].field_mappings[0].reasoning
        == "Purchase order number."
    )

    assert (
        updated_approval.current_mapping
        .entity_mappings[0].field_mappings[0].reasoning
        == "User reviewed and confirmed the purchase order number."
    )

    print("Mapping update and approval reset test passed!")

    # Approve version 2.
    approved = service.approve_mapping(
        approval_id=approval.id,
        target_schema=target_schema,
    )

    assert approved.approval_status == ApprovalStatus.APPROVED
    assert approved.mapping_version == 2
    assert approved.approved_version == 2
    assert approved.approved_at is not None

    print("Mapping approval test passed!")

    # Edit again after approval.
    second_edit = updated_mapping.model_copy(deep=True)

    second_edit.entity_mappings[0].field_mappings[0].reasoning = (
        "User made another correction after approval."
    )

    revised_approval = service.update_mapping(
        approval_id=approval.id,
        data=MappingApprovalUpdate(
            mapping_result=second_edit
        ),
        target_schema=target_schema,
    )

    assert revised_approval.mapping_version == 3
    assert revised_approval.approval_status == ApprovalStatus.PENDING_REVIEW
    assert revised_approval.approved_version is None
    assert revised_approval.approved_at is None

    assert (
        revised_approval.original_mapping
        .entity_mappings[0].field_mappings[0].reasoning
        == "Purchase order number."
    )

    assert (
        revised_approval.current_mapping
        .entity_mappings[0].field_mappings[0].reasoning
        == "User made another correction after approval."
    )

    history = service.get_history(approval.id)

    assert [item.action.value for item in history] == [
        "created",
        "mapping_updated",
        "approved",
        "mapping_updated",
    ]

    print("Approved mapping revision test passed!")


def test_reject_mapping():
    service = ApprovalService()

    mapping = MappingResult(
        entity_mappings=[],
        relationship_mappings=[],
        notes=["Test mapping"],
    )

    approval = create_test_approval(service, mapping)

    rejected = service.reject_mapping(
        approval_id=approval.id,
        reason="Incorrect target field mapping.",
    )

    assert rejected.approval_status == ApprovalStatus.REJECTED
    assert rejected.rejected_at is not None
    assert rejected.approved_version is None

    # Rejected mappings cannot be approved directly.
    try:
        service.approve_mapping(
            approval_id=approval.id,
            target_schema=SchemaProvider.get_procurement_schema(),
        )
        assert False, "Rejected mapping should not be approved."
    except ValueError as exc:
        assert "Rejected mapping" in str(exc)

    history = service.get_history(approval.id)

    assert len(history) == 2
    assert history[-1].action.value == "rejected"
    assert history[-1].details == "Incorrect target field mapping."

    print("Mapping rejection test passed!")


def test_edit_rejected_mapping():
    service = ApprovalService()

    target_schema, file_profile, mapping = (
        build_purchase_order_context()
    )

    approval = create_test_approval(service, mapping, file_profile)

    # Reject version 1.
    rejected = service.reject_mapping(
        approval_id=approval.id,
        reason="Supplier mapping needs correction.",
    )

    assert rejected.approval_status == ApprovalStatus.REJECTED

    # User revises the rejected mapping.
    revised_mapping = mapping.model_copy(deep=True)

    revised_mapping.entity_mappings[0].field_mappings[1].reasoning = (
        "User verified the supplier lookup."
    )

    revised = service.update_mapping(
        approval_id=approval.id,
        data=MappingApprovalUpdate(
            mapping_result=revised_mapping
        ),
        target_schema=target_schema,
    )

    # Rejection must reset after revision.
    assert revised.approval_status == ApprovalStatus.PENDING_REVIEW
    assert revised.mapping_version == 2
    assert revised.approved_version is None
    assert revised.rejected_at is None

    # Original mapping must remain unchanged.
    assert (
        revised.original_mapping
        .entity_mappings[0].field_mappings[1].reasoning
        == "Supplier name lookup."
    )

    # Current mapping must contain the revision.
    assert (
        revised.current_mapping
        .entity_mappings[0].field_mappings[1].reasoning
        == "User verified the supplier lookup."
    )

    # User can now approve the revised mapping.
    approved = service.approve_mapping(
        approval_id=approval.id,
        target_schema=target_schema,
    )

    assert approved.approval_status == ApprovalStatus.APPROVED
    assert approved.mapping_version == 2
    assert approved.approved_version == 2

    history = service.get_history(approval.id)

    assert [item.action.value for item in history] == [
        "created",
        "rejected",
        "mapping_updated",
        "approved",
    ]

    print("Rejected mapping revision test passed!")


def test_defensive_copying():
    service = ApprovalService()

    mapping = MappingResult(
        entity_mappings=[],
        relationship_mappings=[],
        notes=["Original mapping"],
    )

    approval = create_test_approval(service, mapping)

    # Retrieve approval and modify the returned copy.
    retrieved = service.get_approval(approval.id)

    retrieved.current_mapping.notes.append("External modification")

    # Stored approval must remain unchanged.
    stored = service.get_approval(approval.id)

    assert stored.current_mapping.notes == ["Original mapping"]

    # Retrieve history and modify the returned history item.
    history = service.get_history(approval.id)

    history[0].details = "Externally modified history"

    # Stored history must remain unchanged.
    stored_history = service.get_history(approval.id)

    assert stored_history[0].details == (
        "AI mapping submitted for human review."
    )

    print("Defensive copying test passed!")


def test_file_profile_defensive_copying():
    service = ApprovalService()

    mapping = MappingResult(
        entity_mappings=[],
        relationship_mappings=[],
        notes=[],
    )

    file_profile = {
        "sheets": [
            {
                "sheet_name": "Purchase Orders",
                "columns": [
                    {"name": "PO Number", "data_type": "string"}
                ],
            }
        ]
    }

    approval = service.create_approval(
        MappingApprovalCreate(
            import_batch_id=uuid4(),
            mapping_result=mapping,
            file_profile=file_profile,
        )
    )

    # Modify the original input.
    file_profile["sheets"][0]["sheet_name"] = "Modified Sheet"

    # Verify stored profile was not affected.
    stored_approval = service.get_approval(approval.id)

    assert (
        stored_approval.file_profile["sheets"][0]["sheet_name"]
        == "Purchase Orders"
    )

    # Modify the returned approval.
    stored_approval.file_profile["sheets"][0]["sheet_name"] = (
        "Another Modification"
    )

    # Verify internal stored profile remains unchanged.
    final_approval = service.get_approval(approval.id)

    assert (
        final_approval.file_profile["sheets"][0]["sheet_name"]
        == "Purchase Orders"
    )

    print("File profile defensive copying test passed!")


if __name__ == "__main__":
    test_create_approval()
    test_update_mapping_resets_approval()
    test_reject_mapping()
    test_edit_rejected_mapping()
    test_defensive_copying()
    test_file_profile_defensive_copying()
