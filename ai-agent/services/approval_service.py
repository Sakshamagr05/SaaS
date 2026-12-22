from datetime import datetime, timezone
from uuid import UUID

from sqlmodel import Session, select

from models.approval import MappingApproval
from models.mapping_version import MappingVersion
from models.approval_history import MappingApprovalHistory

from schemas.approval import (
    ApprovalStatus,
    ApprovalAction,
    MappingApprovalCreate,
    MappingApprovalRead,
    MappingApprovalUpdate,
    MappingApprovalHistory as MappingApprovalHistorySchema,
)

from schemas.mapping import MappingResult
from schemas.target_schema import TargetSchema

from services.mapping_validation_service import MappingValidationService
from services.mapping_quality_service import MappingQualityService
from services.mapping_memory_service import MappingMemoryService

class ApprovalService:
    """
    Manages human approval of AI-generated mappings
    using persistent database storage.
    """

    def create_approval(
        self,
        session: Session,
        data: MappingApprovalCreate,
    ) -> MappingApprovalRead:

        try:
            # 1. Create approval database record
            approval = MappingApproval(
                account_id=data.account_id,
                import_batch_id=data.import_batch_id,
                approval_status=ApprovalStatus.PENDING_REVIEW.value,
                current_version=1,
                file_profile=data.file_profile,
            )

            session.add(approval)
            session.flush()

            # 2. Store initial mapping as version 1
            mapping_data = data.mapping_result.model_dump(mode="json")

            version = MappingVersion(
                approval_id=approval.id,
                version_number=1,
                mapping_data=mapping_data,
                quality_report=data.quality_report,
            )

            session.add(version)

            # 3. Store creation history
            history = MappingApprovalHistory(
                approval_id=approval.id,
                action=ApprovalAction.CREATED.value,
                previous_version=None,
                new_version=1,
                details="AI mapping submitted for human review.",
            )

            session.add(history)

            # 4. Save all records together
            session.commit()
            session.refresh(approval)

            # 5. Return existing API response format
            return MappingApprovalRead(
                id=approval.id,
                import_batch_id=approval.import_batch_id,
                original_mapping=data.mapping_result,
                current_mapping=data.mapping_result,
                file_profile=approval.file_profile,
                quality_report=data.quality_report,
                approval_status=ApprovalStatus(approval.approval_status),
                mapping_version=approval.current_version,
                approved_version=approval.approved_version,
                created_at=approval.created_at,
                updated_at=approval.updated_at,
                approved_at=approval.approved_at,
                rejected_at=approval.rejected_at,
            )

        except Exception:
            session.rollback()
            raise

    def get_approval(
        self,
        session: Session,
        approval_id: UUID,
    ) -> MappingApprovalRead:
        """
        Retrieve an approval record from the database.
        """

        # 1. Fetch approval
        approval = session.get(MappingApproval, approval_id)

        if approval is None:
            raise ValueError("Mapping approval record not found.")

        # 2. Fetch original mapping (version 1)
        original_version = session.exec(
            select(MappingVersion).where(
                MappingVersion.approval_id == approval_id,
                MappingVersion.version_number == 1,
            )
        ).first()

        # 3. Fetch current mapping
        current_version = session.exec(
            select(MappingVersion).where(
                MappingVersion.approval_id == approval_id,
                MappingVersion.version_number == approval.current_version,
            )
        ).first()

        if original_version is None or current_version is None:
            raise ValueError("Mapping version record not found.")

        # 4. Convert stored JSON into MappingResult objects
        original_mapping = MappingResult.model_validate(
            original_version.mapping_data
        )

        current_mapping = MappingResult.model_validate(
            current_version.mapping_data
        )

        # 5. Build API response
        return MappingApprovalRead(
            id=approval.id,
            import_batch_id=approval.import_batch_id,
            original_mapping=original_mapping,
            current_mapping=current_mapping,
            file_profile=approval.file_profile,
            quality_report=current_version.quality_report,
            approval_status=ApprovalStatus(approval.approval_status),
            mapping_version=approval.current_version,
            approved_version=approval.approved_version,
            created_at=approval.created_at,
            updated_at=approval.updated_at,
            approved_at=approval.approved_at,
            rejected_at=approval.rejected_at,
        )

    def update_mapping(
        self,
        session: Session,
        approval_id: UUID,
        data: MappingApprovalUpdate,
        target_schema: TargetSchema,
    ) -> MappingApprovalRead:
        """
        Update mapping in the database.

        Every edit creates a new version and resets
        approval status to pending_review.
        """

        try:
            # 1. Fetch approval and lock it during the transaction
            approval = session.exec(
                select(MappingApproval)
                .where(MappingApproval.id == approval_id)
                .with_for_update()
            ).first()

            if approval is None:
                raise ValueError("Mapping approval record not found.")

            # 2. Validate the updated mapping
            errors = MappingValidationService.validate_all(
                data.mapping_result,
                target_schema,
                approval.file_profile,
            )

            if errors:
                raise ValueError(
                    "Mapping validation failed: " + "; ".join(errors)
                )

            # 3. Recalculate mapping quality
            quality_report = MappingQualityService.analyze(
                data.mapping_result,
                target_schema,
            )

            # 4. Calculate new version
            previous_version = approval.current_version
            new_version = previous_version + 1

            # 5. Store new mapping version
            version = MappingVersion(
                approval_id=approval_id,
                version_number=new_version,
                mapping_data=data.mapping_result.model_dump(mode="json"),
                quality_report=quality_report,
            )

            session.add(version)

            # 6. Update approval record
            approval.current_version = new_version
            approval.approval_status = ApprovalStatus.PENDING_REVIEW.value
            approval.approved_version = None
            approval.approved_at = None
            approval.rejected_at = None
            approval.updated_at = datetime.now(timezone.utc)

            session.add(approval)

            # 7. Add history event
            history = MappingApprovalHistory(
                approval_id=approval_id,
                action=ApprovalAction.MAPPING_UPDATED.value,
                previous_version=previous_version,
                new_version=new_version,
                details="User updated the mapping. Approval reset.",
            )

            session.add(history)

            # 8. Commit everything together
            session.commit()

            session.refresh(approval)

            # 9. Return API response
            return MappingApprovalRead(
                id=approval.id,
                import_batch_id=approval.import_batch_id,
                original_mapping=MappingResult.model_validate(
                    session.exec(
                        select(MappingVersion).where(
                            MappingVersion.approval_id == approval_id,
                            MappingVersion.version_number == 1,
                        )
                    ).first().mapping_data
                ),
                current_mapping=data.mapping_result,
                file_profile=approval.file_profile,
                quality_report=quality_report,
                approval_status=ApprovalStatus(approval.approval_status),
                mapping_version=approval.current_version,
                approved_version=approval.approved_version,
                created_at=approval.created_at,
                updated_at=approval.updated_at,
                approved_at=approval.approved_at,
                rejected_at=approval.rejected_at,
            )

        except Exception:
            session.rollback()
            raise

    def approve_mapping(
        self,
        session: Session,
        approval_id: UUID,
        target_schema: TargetSchema,
        actor_id: UUID | None = None,
    ) -> MappingApprovalRead:
        """
        Approve the current mapping version in the database.
        """

        try:
            # 1. Fetch and lock approval record
            approval = session.exec(
                select(MappingApproval)
                .where(MappingApproval.id == approval_id)
                .with_for_update()
            ).first()

            if approval is None:
                raise ValueError("Mapping approval record not found.")

            # 2. Check approval status
            if approval.approval_status == ApprovalStatus.APPROVED.value:
                raise ValueError("This mapping version is already approved.")

            if approval.approval_status == ApprovalStatus.REJECTED.value:
                raise ValueError(
                    "Rejected mapping must be revised before approval."
                )

            # 3. Fetch current mapping version
            current_version = session.exec(
                select(MappingVersion).where(
                    MappingVersion.approval_id == approval_id,
                    MappingVersion.version_number == approval.current_version,
                )
            ).first()

            if current_version is None:
                raise ValueError("Current mapping version not found.")

            current_mapping = MappingResult.model_validate(
                current_version.mapping_data
            )

            # 4. Validate mapping
            errors = MappingValidationService.validate_all(
                current_mapping,
                target_schema,
                approval.file_profile,
            )

            if errors:
                raise ValueError(
                    "Mapping validation failed: " + "; ".join(errors)
                )

            # 5. Recalculate quality
            quality_report = MappingQualityService.analyze(
                current_mapping,
                target_schema,
            )

            if not quality_report.get("is_complete", False):
                raise ValueError(
                    "Mapping is incomplete and cannot be approved."
                )

            # 6. Update current version's quality report
            current_version.quality_report = quality_report
            session.add(current_version)

            # 7. Update approval record
            now = datetime.now(timezone.utc)

            approval.approval_status = ApprovalStatus.APPROVED.value
            approval.approved_version = approval.current_version
            approval.approved_at = now
            approval.rejected_at = None
            approval.updated_at = now

            session.add(approval)

            # 8. Add approval history
            history = MappingApprovalHistory(
                approval_id=approval_id,
                action=ApprovalAction.APPROVED.value,
                previous_version=approval.current_version,
                new_version=approval.current_version,
                actor_id=actor_id,
                details="User approved the current mapping version.",
            )

            session.add(history)

            MappingMemoryService.save_approved_mappings(
                session=session,
                approval_id=approval_id,
                commit=False,
            )
            
            # 9. Commit transaction
            session.commit()
            session.refresh(approval)

            # 10. Fetch original mapping
            original_version = session.exec(
                select(MappingVersion).where(
                    MappingVersion.approval_id == approval_id,
                    MappingVersion.version_number == 1,
                )
            ).first()

            if original_version is None:
                raise ValueError("Original mapping version not found.")

            return MappingApprovalRead(
                id=approval.id,
                import_batch_id=approval.import_batch_id,
                original_mapping=MappingResult.model_validate(
                    original_version.mapping_data
                ),
                current_mapping=current_mapping,
                file_profile=approval.file_profile,
                quality_report=quality_report,
                approval_status=ApprovalStatus(approval.approval_status),
                mapping_version=approval.current_version,
                approved_version=approval.approved_version,
                created_at=approval.created_at,
                updated_at=approval.updated_at,
                approved_at=approval.approved_at,
                rejected_at=approval.rejected_at,
            )

        except Exception:
            session.rollback()
            raise


    def reject_mapping(
        self,
        session: Session,
        approval_id: UUID,
        reason: str,
        actor_id: UUID | None = None,
    ) -> MappingApprovalRead:
        """
        Reject the current mapping version and save the rejection in the database.
        """

        try:
            # 1. Fetch and lock the approval record
            statement = (
                select(MappingApproval)
                .where(MappingApproval.id == approval_id)
                .with_for_update()
            )
            approval = session.exec(statement).first()

            if not approval:
                raise ValueError("Mapping approval record not found.")

            # 2. Check rejection rules
            if approval.approval_status == ApprovalStatus.APPROVED.value:
                raise ValueError(
                    "Approved mapping must be edited before rejection."
                )

            if approval.approval_status == ApprovalStatus.REJECTED.value:
                raise ValueError("This mapping version is already rejected.")

            if not reason or not reason.strip():
                raise ValueError("Rejection reason is required.")

            # 3. Fetch the current mapping version
            current_version = session.exec(
                select(MappingVersion).where(
                    MappingVersion.approval_id == approval_id,
                    MappingVersion.version_number == approval.current_version,
                )
            ).first()

            if not current_version:
                raise ValueError("Current mapping version not found.")

            # 4. Update approval status
            now = datetime.now(timezone.utc)

            approval.approval_status = ApprovalStatus.REJECTED.value
            approval.approved_version = None
            approval.approved_at = None
            approval.rejected_at = now
            approval.updated_at = now

            # 5. Add rejection history
            history = MappingApprovalHistory(
                approval_id=approval_id,
                action=ApprovalAction.REJECTED.value,
                previous_version=approval.current_version,
                new_version=approval.current_version,
                actor_id=actor_id,
                details=reason.strip(),
            )
            session.add(history)

            # 6. Commit both changes together
            session.add(approval)
            session.commit()
            session.refresh(approval)

            # 7. Fetch original mapping (version 1)
            original_version = session.exec(
                select(MappingVersion).where(
                    MappingVersion.approval_id == approval_id,
                    MappingVersion.version_number == 1,
                )
            ).first()

            if not original_version:
                raise ValueError("Original mapping version not found.")

            # 8. Prepare response
            return MappingApprovalRead(
                id=approval.id,
                import_batch_id=approval.import_batch_id,
                original_mapping=MappingResult.model_validate(
                    original_version.mapping_data
                ),
                current_mapping=MappingResult.model_validate(
                    current_version.mapping_data
                ),
                file_profile=approval.file_profile,
                quality_report=current_version.quality_report,
                approval_status=approval.approval_status,
                mapping_version=approval.current_version,
                approved_version=approval.approved_version,
                created_at=approval.created_at,
                updated_at=approval.updated_at,
                approved_at=approval.approved_at,
                rejected_at=approval.rejected_at,
            )

        except Exception:
            session.rollback()
            raise


    def get_history(
        self,
        session: Session,
        approval_id: UUID,
    ) -> list[MappingApprovalHistorySchema]:
        """
        Retrieve approval history from the database.
        """

        # 1. Check whether the approval exists
        approval = session.get(MappingApproval, approval_id)

        if not approval:
            raise ValueError("Mapping approval record not found.")

        # 2. Fetch history records in chronological order
        statement = (
            select(MappingApprovalHistory)
            .where(MappingApprovalHistory.approval_id == approval_id)
            .order_by(
                MappingApprovalHistory.created_at,
                MappingApprovalHistory.id,
            )
        )

        history_records = session.exec(statement).all()

        # 3. Convert database models into Pydantic response schemas
        return [
            MappingApprovalHistorySchema(
                id=item.id,
                approval_id=item.approval_id,
                action=ApprovalAction(item.action),
                previous_version=item.previous_version,
                new_version=item.new_version,
                actor_id=item.actor_id,
                details=item.details,
                created_at=item.created_at,
            )
            for item in history_records
        ]


    