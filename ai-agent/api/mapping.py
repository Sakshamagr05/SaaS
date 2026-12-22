
from fastapi import APIRouter, HTTPException

from schemas.mapping_request import MappingGenerateRequest
from services.schema_provider import SchemaProvider
from graph.workflow import mapping_graph


router = APIRouter(
    prefix="/mapping",
    tags=["AI Mapping"],
)


@router.post("/generate")
def generate_mapping(data: MappingGenerateRequest):

    try:
        # 1. Load target schema with related entities.
        target_schema = SchemaProvider.get_entity_with_relationships(
            data.target_entity
        )

        # 2. Prepare initial LangGraph state.
        initial_state = {
            "account_id": data.account_id,
            "file_profile": data.file_profile,
            "target_schema": target_schema,
            "mapping_result": None,
            "validation_errors": [],
            "is_valid": False,
            "quality_report": {},
            "retry_count": 0,
            "max_retries": data.max_retries,
            "error": None,
            "status": "started",
            "mapping_suggestions": [],
        }

        # 3. Execute AI mapping workflow.
        result = mapping_graph.invoke(initial_state)

        # 4. Return structured response.
        mapping_result = result.get("mapping_result")

        return {
            "status": result.get("status"),
            "is_valid": result.get("is_valid", False),
            "mapping_result": (
                mapping_result.model_dump()
                if mapping_result else None
            ),
            "validation_errors": result.get(
                "validation_errors", []
            ),
            "quality_report": result.get(
                "quality_report", {}
            ),
            "error": result.get("error"),
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"AI mapping generation failed: {str(exc)}",
        )
