
from schemas.mapping import MappingResult
from schemas.target_schema import TargetSchema

from services.llm_service import get_llm
from prompts.mapping_prompt import MappingPrompt


class MappingService:

    @staticmethod
    def generate_mapping(
        file_profile: dict,
        target_schema: TargetSchema,
        previous_mapping: dict | None = None,
        validation_errors: list[str] | None = None,
        mapping_suggestions: list[dict] | None = None,
    ) -> MappingResult:

        # Build the mapping prompt.
        prompt = MappingPrompt.build_prompt(
            file_profile=file_profile,
            target_schema=target_schema,
            previous_mapping=previous_mapping,
            validation_errors=validation_errors,
            mapping_suggestions=mapping_suggestions,
        )

        prompt += f"""

        IMPORTANT:
        Return a valid JSON object only.
        Do not use Markdown code fences.
        Do not include explanations outside the JSON object.

        The JSON must follow this exact Pydantic schema:

        {MappingResult.model_json_schema()}
        """

        # Initialize Groq LLM.
        llm = get_llm()

        # Configure structured output.
        structured_llm = llm.with_structured_output(
            MappingResult,
            method="json_mode",
        )

        # Generate structured mapping.
        result = structured_llm.invoke(prompt)

        return result
