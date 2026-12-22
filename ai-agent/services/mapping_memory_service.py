
from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID

from sqlmodel import Session, select

from models.mapping_memory import MappingMemory
from models.approval import MappingApproval
from models.mapping_version import MappingVersion

from schemas.mapping import MappingResult



class MappingMemoryService:


    @staticmethod
    def save_approved_mappings(
        session: Session,
        approval_id: UUID,
        commit: bool = True,
    ) -> int:
        """
        Save mappings from an approved approval record
        into account-specific mapping memory.

        Returns the number of mappings saved or updated.

        Transaction handling:
        - commit=True: This method commits its changes.
        - commit=False: The caller manages the transaction.
        """

        # 1. Fetch approval record
        approval = session.get(MappingApproval, approval_id)

        if approval is None:
            raise ValueError("Mapping approval record not found.")

        # 2. Ensure approval is approved
        if approval.approval_status != "approved":
            raise ValueError(
                "Only approved mappings can be saved to memory."
            )

        if approval.approved_version is None:
            raise ValueError("Approved mapping version not found.")

        # 3. Fetch the exact approved mapping version
        version = session.exec(
            select(MappingVersion).where(
                MappingVersion.approval_id == approval_id,
                MappingVersion.version_number == approval.approved_version,
            )
        ).first()

        if version is None:
            raise ValueError("Approved mapping version not found.")

        mapping_result = MappingResult.model_validate(
            version.mapping_data
        )

        saved_count = 0

        # 4. Process each entity mapping
        for entity_mapping in mapping_result.entity_mappings:

            source_entity = (
                entity_mapping.source_sheet_name or "default"
            )

            target_entity = entity_mapping.target_entity

            for field_mapping in entity_mapping.field_mappings:

                # Save only confirmed mappings
                if (
                    field_mapping.status != "mapped"
                    or not field_mapping.target_field
                ):
                    continue

                source_column = field_mapping.source_column.column_name
                target_field = field_mapping.target_field

                # 5. Identify mapping type
                mapping_type = (
                    "lookup" if field_mapping.lookup else "direct"
                )

                # 6. Store additional mapping configuration
                mapping_config = {
                    "sheet_name": field_mapping.source_column.sheet_name,
                    "column_id": field_mapping.source_column.column_id,
                    "column_position": (
                        field_mapping.source_column.column_position
                    ),
                    "reasoning": field_mapping.reasoning,
                }

                if field_mapping.lookup:
                    mapping_config["lookup"] = (
                        field_mapping.lookup.model_dump(mode="json")
                    )

                # 7. Find existing memory for this pattern
                existing_memory = session.exec(
                    select(MappingMemory).where(
                        MappingMemory.account_id == approval.account_id,
                        MappingMemory.source_entity == source_entity,
                        MappingMemory.target_entity == target_entity,
                        MappingMemory.source_column == source_column,
                        MappingMemory.target_field == target_field,
                    )
                ).first()

                if existing_memory:
                    # Update existing memory
                    existing_memory.mapping_type = mapping_type
                    existing_memory.mapping_config = mapping_config
                    existing_memory.confidence = Decimal(
                        str(field_mapping.confidence)
                    )

                    session.add(existing_memory)

                else:
                    # Create new memory
                    memory = MappingMemory(
                        account_id=approval.account_id,
                        source_entity=source_entity,
                        target_entity=target_entity,
                        source_column=source_column,
                        target_field=target_field,
                        mapping_type=mapping_type,
                        mapping_config=mapping_config,
                        confidence=Decimal(
                            str(field_mapping.confidence)
                        ),
                        usage_count=0,
                    )

                    session.add(memory)

                saved_count += 1

        # 8. Commit or flush memory records
        if commit:
            session.commit()
        else:
            session.flush()

        return saved_count


    @staticmethod
    def get_mapping_suggestions(
        session: Session,
        account_id: UUID,
        source_entity: str,
        target_entity: str,
        source_columns: list[str],
        min_confidence: Decimal = Decimal("0.700"),
    ) -> list[MappingMemory]:
        """
        Retrieve previously approved mapping patterns
        for the given account and source columns.
        """

        if not source_columns:
            return []

        statement = (
            select(MappingMemory)
            .where(
                MappingMemory.account_id == account_id,
                MappingMemory.source_entity == source_entity,
                MappingMemory.target_entity == target_entity,
                MappingMemory.source_column.in_(source_columns),
                MappingMemory.confidence >= min_confidence,
            )
            .order_by(
                MappingMemory.confidence.desc(),
                MappingMemory.usage_count.desc(),
            )
        )

        return session.exec(statement).all()


    @staticmethod
    def mark_mapping_used(
        session: Session,
        account_id: UUID,
        memory_id: UUID,
    ) -> None:
        """
        Increment usage count when a mapping memory is reused.
        """

        try:
            memory = session.exec(
                select(MappingMemory)
                .where(
                    MappingMemory.id == memory_id,
                    MappingMemory.account_id == account_id,
                )
                .with_for_update()
            ).first()

            if memory is None:
                raise ValueError("Mapping memory record not found.")

            memory.usage_count += 1
            memory.last_used_at = datetime.now(timezone.utc)

            session.add(memory)
            session.commit()

        except Exception:
            session.rollback()
            raise
