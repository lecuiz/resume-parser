import spacy

from resume_parser.config import get_settings
from resume_parser.exceptions import ExtractionError, LLMServiceError, SpacyModelError
from resume_parser.extractors.base import FieldExtractor

_PROMPT = (
    "You are a resume-parsing assistant. "
    "Extract the full name of the person from the resume text below. "
    "Return ONLY the name as a plain string — no quotes, no commentary.\n\n"
    "Resume text:\n{text}"
)


class NameExtractor(FieldExtractor):
    """NER-based name extraction using spaCy, with Gemini LLM fallback.

    Requires the spaCy model to be downloaded first:
        python -m spacy download en_core_web_sm
    """

    def extract(self, text: str) -> str:
        if not text or not text.strip():
            raise ExtractionError("Cannot extract name from empty text")

        name = self._try_spacy(text)
        if name:
            return name

        return self._extract_with_gemini(text)

    @staticmethod
    def _try_spacy(text: str) -> str | None:
        try:
            nlp = spacy.load("en_core_web_sm")
        except OSError as exc:
            raise SpacyModelError(
                "spaCy model 'en_core_web_sm' not found. "
                "Run: python -m spacy download en_core_web_sm"
            ) from exc

        doc = nlp(text)
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                return ent.text
        return None

    @staticmethod
    def _extract_with_gemini(text: str) -> str:
        from google import genai

        settings = get_settings()
        api_key = settings.require_gemini_api_key()

        try:
            client = genai.Client(api_key=api_key)
            response = client.models.generate_content(
                model=settings.gemini_model,
                contents=_PROMPT.format(text=text[:4000]),
            )
            return response.text.strip()
        except Exception as exc:
            raise LLMServiceError(
                f"Gemini name extraction failed: {exc}"
            ) from exc
