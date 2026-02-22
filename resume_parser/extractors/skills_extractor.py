from pydantic import BaseModel, ValidationError

from resume_parser.config import get_settings
from resume_parser.exceptions import ExtractionError, LLMServiceError
from resume_parser.extractors.base import FieldExtractor

_PROMPT = (
    "You are a resume-parsing assistant. "
    "Extract every technical and professional skill mentioned in the resume text below.\n\n"
    "Resume text:\n{text}"
)


class SkillsList(BaseModel):
    skills: list[str]


class SkillsExtractor(FieldExtractor):
    """LLM-based skills extraction via the Gemini API with structured output."""

    def extract(self, text: str) -> list[str]:
        if not text or not text.strip():
            raise ExtractionError("Cannot extract skills from empty text")

        from google import genai

        settings = get_settings()
        api_key = settings.require_gemini_api_key()

        try:
            client = genai.Client(api_key=api_key)
            response = client.models.generate_content(
                model=settings.gemini_model,
                contents=_PROMPT.format(text=text),
                config=genai.types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=SkillsList,
                ),
            )
        except Exception as exc:
            raise LLMServiceError(
                f"Gemini skills extraction API call failed: {exc}"
            ) from exc

        try:
            parsed = SkillsList.model_validate_json(response.text)
        except ValidationError as exc:
            raise ExtractionError(
                f"Gemini returned invalid JSON for skills: {exc}"
            ) from exc

        return parsed.skills
