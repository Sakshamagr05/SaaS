
from uuid import UUID

from sqlmodel import Session, select

from database import engine
from models.mapping_memory import MappingMemory
from services.mapping_memory_service import MappingMemoryService


account_id = UUID("019b1234-5678-7abc-8def-123456789012")

with Session(engine) as session:

    # 1. Fetch the Supplier Name mapping
    memory = session.exec(
        select(MappingMemory).where(
            MappingMemory.account_id == account_id,
            MappingMemory.source_column == "Supplier Name",
            MappingMemory.target_field == "supplier_name",
        )
    ).first()

    if memory is None:
        raise ValueError("Mapping memory not found.")

    print("Before reuse:", memory.usage_count)

    # 2. Mark the mapping as reused
    MappingMemoryService.mark_mapping_used(
        session=session,
        account_id=account_id,
        memory_id=memory.id,
    )

    # 3. Fetch updated record
    session.refresh(memory)

    print("After reuse:", memory.usage_count)
    print("Last used at:", memory.last_used_at)
