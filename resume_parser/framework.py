from pathlib import Path

from resume_parser.coordinator import ResumeExtractor
from resume_parser.exceptions import FileParsingError, UnsupportedFileTypeError
from resume_parser.models import ResumeData
from resume_parser.parsers.base import FileParser
from resume_parser.parsers.pdf_parser import PDFParser
from resume_parser.parsers.word_parser import WordParser

PARSER_REGISTRY: dict[str, type[FileParser]] = {
    ".pdf": PDFParser,
    ".docx": WordParser,
    ".doc": WordParser,
}


class ResumeParserFramework:
    """Top-level facade: file parsing + field extraction in one call.

    If *parser* is ``None`` the framework auto-selects based on file suffix.
    """

    def __init__(
        self,
        extractor: ResumeExtractor,
        parser: FileParser | None = None,
    ):
        self._extractor = extractor
        self._explicit_parser = parser

    def _resolve_parser(self, file_path: str) -> FileParser:
        if self._explicit_parser is not None:
            return self._explicit_parser
        suffix = Path(file_path).suffix.lower()
        parser_cls = PARSER_REGISTRY.get(suffix)
        if parser_cls is None:
            raise UnsupportedFileTypeError(
                f"Unsupported file type '{suffix}'. "
                f"Supported: {', '.join(PARSER_REGISTRY)}"
            )
        return parser_cls()

    def parse_resume(self, file_path: str) -> ResumeData:
        if not Path(file_path).exists():
            raise FileParsingError(f"File not found: {file_path}")
        parser = self._resolve_parser(file_path)
        text = parser.parse(file_path)
        return self._extractor.extract(text)
