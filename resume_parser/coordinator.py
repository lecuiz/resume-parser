from resume_parser.exceptions import ExtractionError, ResumeParserError
from resume_parser.extractors.base import FieldExtractor
from resume_parser.models import ResumeData


class ResumeExtractor:
    """Orchestrates field extraction over resume text.

    Accepts a dict mapping field names ("name", "email", "skills") to
    concrete FieldExtractor instances.
    """

    REQUIRED_FIELDS = {"name", "email", "skills"}

    def __init__(self, extractors: dict[str, FieldExtractor]):
        missing = self.REQUIRED_FIELDS - set(extractors)
        if missing:
            raise ValueError(
                f"Missing extractors for required fields: {missing}"
            )
        self._extractors = extractors

    def extract(self, text: str) -> ResumeData:
        fields: dict = {}
        errors: list[str] = []

        for field_name, extractor in self._extractors.items():
            try:
                fields[field_name] = extractor.extract(text)
            except ResumeParserError:
                raise
            except Exception as exc:
                errors.append(f"{field_name}: {exc}")

        if errors:
            raise ExtractionError(
                "One or more fields failed extraction:\n"
                + "\n".join(errors)
            )

        return ResumeData(**fields)
