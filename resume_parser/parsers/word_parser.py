from pathlib import Path

from docx import Document

from resume_parser.exceptions import FileParsingError
from resume_parser.parsers.base import FileParser


class WordParser(FileParser):
    """Extract text from a .docx file using python-docx."""

    def parse(self, file_path: str) -> str:
        path = Path(file_path)
        if not path.exists():
            raise FileParsingError(f"Word document not found: {file_path}")
        if path.suffix.lower() not in (".docx", ".doc"):
            raise FileParsingError(
                f"Expected a .docx/.doc file, got: {path.suffix}"
            )

        try:
            doc = Document(file_path)
            return "\n".join(p.text for p in doc.paragraphs)
        except FileParsingError:
            raise
        except Exception as exc:
            raise FileParsingError(
                f"Failed to read Word document: {exc}"
            ) from exc
