import copy

from uuid import UUID
from datetime import datetime, timezone

from schemas.approval import (
    ApprovalStatus,
    ApprovalAction,
    MappingApprovalCreate,
    MappingApprovalRead,
    MappingApprovalUpdate,
    MappingApprovalHistory,
)

from schemas.mapping import MappingResult
from schemas.target_schema import TargetSchema

from services.mapping_validation_service import MappingValidationService
from services.mapping_quality_service import MappingQualityService


class ApprovalService:
    """
    Manages human approval of AI-generated mappings.

    This version uses in-memory storage.
    It can later be replaced with a database repository.
    """

    def __init__(self):
        self._approvals: dict[UUID, MappingApprovalRead] = {}
        self._history: dict[UUID, list[MappingApprovalHistory]] = {}

    def create_approval(
        self,
        data: MappingApprovalCreate,
    ) -> MappingApprovalRead:
        """
        Create an approval record from an AI-generated mapping.
        """

        approval = MappingApprovalRead(
            import_batch_id=data.import_batch_id,
            original_mapping=data.mapping_result.model_copy(deep=True),
            current_mapping=data.mapping_result.model_copy(deep=True),
            file_profile=copy.deepcopy(data.file_profile),
            quality_report=data.quality_report,
        )

        self._approvals[approval.id] = approval
        self._history[approval.id] = []

        self._add_history(
            approval_id=approval.id,
            action=ApprovalAction.CREATED,
            previous_version=None,
            new_version=1,
            details="AI mapping submitted for human review.",
        )

        return approval.model_copy(deep=True)

    def get_approval(self, approval_id: UUID) -> MappingApprovalRead:
        """
        Retrieve an approval record.
        """

        approval = self._approvals.get(approval_id)

        if approval is None:
            raise ValueError("Mapping approval record not found.")

        return approval.model_copy(deep=True)

    def update_mapping(
        self,
        approval_id: UUID,
        data: MappingApprovalUpdate,
        target_schema: TargetSchema,
    ) -> MappingApprovalRead:
        """
        Update a mapping after user edits.

        Every edit increments the mapping version and resets
        approval status to pending_review.
        """

        approval = self._get_internal_approval(approval_id)

        errors = MappingValidationService.validate_all(
            data.mapping_result,
            target_schema,
            approval.file_profile,
        )

        if errors:
            raise ValueError(
                "Mapping validation failed: " + "; ".join(errors)
            )

        quality_report = MappingQualityService.analyze(
            data.mapping_result,
            target_schema,
        )

        previous_version = approval.mapping_version
        new_version = previous_version + 1

        approval.current_mapping = data.mapping_result.model_copy(
            deep=True
        )

        approval.quality_report = quality_report
        approval.mapping_version = new_version

        approval.approval_status = ApprovalStatus.PENDING_REVIEW
        approval.approved_version = None
        approval.approved_at = None
        approval.rejected_at = None

        approval.updated_at = datetime.now(timezone.utc)

        self._add_history(
            approval_id=approval_id,
            action=ApprovalAction.MAPPING_UPDATED,
            previous_version=previous_version,
            new_version=new_version,
            details="User updated the mapping. Approval reset.",
        )

        return approval.model_copy(deep=True)

    def approve_mapping(
        self,
        approval_id: UUID,
        target_schema: TargetSchema,
        actor_id: UUID | None = None,
    ) -> MappingApprovalRead:
        """
        Approve the current mapping version.

        Invalid or incomplete mappings cannot be approved.
        """

        approval = self._get_internal_approval(approval_id)

        if approval.approval_status == ApprovalStatus.APPROVED:
            raise ValueError("This mapping version is already approved.")

        if approval.approval_status == ApprovalStatus.REJECTED:
            raise ValueError(
                "Rejected mapping must be revised before approval."
            )

        errors = MappingValidationService.validate_all(
            approval.current_mapping,
            target_schema,
            approval.file_profile,
        )

        if errors:
            raise ValueError(
                "Mapping validation failed: " + "; ".join(errors)
            )

        quality_report = MappingQualityService.analyze(
            approval.current_mapping,
            target_schema,
        )

        if not quality_report.get("is_complete", False):
            raise ValueError(
                "Mapping is incomplete and cannot be approved."
            )

        approval.quality_report = quality_report
        approval.approval_status = ApprovalStatus.APPROVED
        approval.approved_version = approval.mapping_version
        approval.approved_at = datetime.now(timezone.utc)
        approval.rejected_at = None
        approval.updated_at = datetime.now(timezone.utc)

        self._add_history(
            approval_id=approval_id,
            action=ApprovalAction.APPROVED,
            previous_version=approval.mapping_version,
            new_version=approval.mapping_version,
            actor_id=actor_id,
            details="User approved the current mapping version.",
        )

        return approval.model_copy(deep=True)

    def reject_mapping(
        self,
        approval_id: UUID,
        reason: str,
        actor_id: UUID | None = None,
    ) -> MappingApprovalRead:
        """
        Reject the current mapping version.
        """

        approval = self._get_internal_approval(approval_id)

        if approval.approval_status == ApprovalStatus.APPROVED:
            raise ValueError(
                "Approved mapping must be edited before rejection."
            )

        if approval.approval_status == ApprovalStatus.REJECTED:
            raise ValueError("This mapping version is already rejected.")

        if not reason or not reason.strip():
            raise ValueError("Rejection reason is required.")

        approval.approval_status = ApprovalStatus.REJECTED
        approval.approved_version = None
        approval.approved_at = None
        approval.rejected_at = datetime.now(timezone.utc)
        approval.updated_at = datetime.now(timezone.utc)

        self._add_history(
            approval_id=approval_id,
            action=ApprovalAction.REJECTED,
            previous_version=approval.mapping_version,
            new_version=approval.mapping_version,
            actor_id=actor_id,
            details=reason.strip(),
        )

        return approval.model_copy(deep=True)

    def get_history(
        self,
        approval_id: UUID,
    ) -> list[MappingApprovalHistory]:
        """
        Retrieve the history of an approval record.
        """

        self._get_internal_approval(approval_id)

        return [
            item.model_copy(deep=True)
            for item in self._history.get(approval_id, [])
        ]

    def _get_internal_approval(
        self,
        approval_id: UUID,
    ) -> MappingApprovalRead:
        """
        Retrieve the internal record for controlled updates.
        """

        approval = self._approvals.get(approval_id)

        if approval is None:
            raise ValueError("Mapping approval record not found.")

        return approval

    def _add_history(
        self,
        approval_id: UUID,
        action: ApprovalAction,
        previous_version: int | None,
        new_version: int,
        details: str,
        actor_id: UUID | None = None,
    ) -> None:
        """
        Add an event to the approval history.
        """

        history_item = MappingApprovalHistory(
            approval_id=approval_id,
            action=action,
            previous_version=previous_version,
            new_version=new_version,
            actor_id=actor_id,
            details=details,
        )

        self._history.setdefault(approval_id, []).append(history_item)
