
from uuid import uuid4

from sqlmodel import Session, select

from database import engine
from models.approval import MappingApproval
from models.mapping_version import MappingVersion
from models.approval_history import MappingApprovalHistory
from models.mapping_memory import MappingMemory
from services.mapping_memory_service import MappingMemoryService


def test_memory_transaction_rollback():
    account_id = uuid4()
    approval_id = uuid4()
    import_batch_id = uuid4()

    test_source_entity = "Rollback_Test_Sheet"
    test_source_column = "Rollback_Test_Column"

    with Session(engine) as session:
        try:
            # 1. Create a temporary pending approval.
            approval = MappingApproval(
                id=approval_id,
                account_id=account_id,
                import_batch_id=import_batch_id,
                approval_status="approved",
                current_version=1,
                approved_version=1,
                file_profile={},
            )

            session.add(approval)
            session.flush()

            # 2. Insert a temporary approved mapping version.
            # The mapping contains one new memory pattern.
            mapping_data = {
                "entity_mappings": [
                    {
                        "source_sheet_name": test_source_entity,
                        "target_entity": "supplier",
                        "field_mappings": [
                            {
                                "source_column": {
                                    "sheet_name": test_source_entity,
                                    "column_id": "column_0",
                                    "column_name": test_source_column,
                                    "column_position": 0,
                                },
                                "target_entity": "supplier",
                                "target_field": "supplier_name",
                                "confidence": 0.95,
                                "reasoning": "Transaction rollback test",
                                "status": "mapped",
                                "lookup": None,
                            }
                        ],
                        "unmapped_columns": [],
                    }
                ],
                "relationship_mappings": [],
                "notes": [],
            }

            version = MappingVersion(
                approval_id=approval_id,
                version_number=1,
                mapping_data=mapping_data,
                quality_report={"is_complete": True},
            )

            session.add(version)
            session.flush()

            # 3. Save mapping memory without committing.
            saved_count = MappingMemoryService.save_approved_mappings(
                session=session,
                approval_id=approval_id,
                commit=False,
            )

            assert saved_count == 1

            # 4. Verify memory exists inside the current transaction.
            memory = session.exec(
                select(MappingMemory).where(
                    MappingMemory.account_id == account_id,
                    MappingMemory.source_column == test_source_column,
                )
            ).first()

            assert memory is not None

            print("Memory flushed successfully.")

            # 5. Simulate failure before the transaction commits.
            raise RuntimeError("Simulated transaction failure")

        except RuntimeError as exc:
            print(f"Expected error: {exc}")
            session.rollback()

        # 6. Verify that approval was rolled back.
        approval_after_rollback = session.get(
            MappingApproval,
            approval_id,
        )

        assert approval_after_rollback is None

        # 7. Verify that mapping version was rolled back.
        version_after_rollback = session.exec(
            select(MappingVersion).where(
                MappingVersion.approval_id == approval_id
            )
        ).first()

        assert version_after_rollback is None

        # 8. Verify that no memory record was committed.
        memory_after_rollback = session.exec(
            select(MappingMemory).where(
                MappingMemory.account_id == account_id,
                MappingMemory.source_column == test_source_column,
            )
        ).first()

        assert memory_after_rollback is None

        # 9. Verify that no approval history was committed.
        history_after_rollback = session.exec(
            select(MappingApprovalHistory).where(
                MappingApprovalHistory.approval_id == approval_id
            )
        ).first()

        assert history_after_rollback is None

        print("\nAll transaction rollback checks passed!")


if __name__ == "__main__":
    test_memory_transaction_rollback()
