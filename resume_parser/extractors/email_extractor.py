import re

from resume_parser.exceptions import ExtractionError
from resume_parser.extractors.base import FieldExtractor

EMAIL_RE = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")


class EmailExtractor(FieldExtractor):
    """Regex-based email extraction."""

    def extract(self, text: str) -> str:
        if not text or not text.strip():
            raise ExtractionError("Cannot extract email from empty text")
        match = EMAIL_RE.search(text)
        return match.group(0) if match else ""
