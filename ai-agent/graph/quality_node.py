
from graph.state import MappingAgentState
from services.mapping_quality_service import MappingQualityService


def quality_node(state: MappingAgentState) -> dict:

    print("Quality Analysis Node: Started")

    mapping_result = state.get("mapping_result")

    if mapping_result is None:
        return {
            "quality_report": {},
            "error": "Mapping result is unavailable.",
            "status": "quality_analysis_failed",
        }

    try:
        quality_report = MappingQualityService.analyze(
            mapping_result=mapping_result,
            target_schema=state["target_schema"],
        )

        print(
            "Quality Analysis Node: Completed",
            f"(Score: {quality_report['quality_score']})",
        )

        return {
            "quality_report": quality_report,
            "status": "quality_analysis_completed",
        }

    except Exception as exc:

        print(f"Quality Analysis Node Error: {exc}")

        return {
            "quality_report": {},
            "error": str(exc),
            "status": "quality_analysis_failed",
        }
