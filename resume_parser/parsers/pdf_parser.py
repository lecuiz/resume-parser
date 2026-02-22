from pathlib import Path

import fitz

from resume_parser.config import get_settings
from resume_parser.exceptions import FileParsingError, LLMServiceError
from resume_parser.parsers.base import FileParser

_MIN_TEXT_LENGTH = 50  # below this, assume the PDF is scanned/image-based


class PDFParser(FileParser):
    """Extract text from a PDF using PyMuPDF, with Gemini OCR fallback.

    If the embedded text is too short (likely a scanned document), the
    parser falls back to sending the PDF to Gemini for OCR.
    """

    def parse(self, file_path: str) -> str:
        path = Path(file_path)
        if not path.exists():
            raise FileParsingError(f"PDF file not found: {file_path}")
        if not path.suffix.lower() == ".pdf":
            raise FileParsingError(f"Expected a .pdf file, got: {path.suffix}")

        try:
            text = self._extract_embedded_text(file_path)
        except Exception as exc:
            raise FileParsingError(
                f"Failed to read PDF with PyMuPDF: {exc}"
            ) from exc

        if len(text.strip()) >= _MIN_TEXT_LENGTH:
            return text
        return self._ocr_with_gemini(file_path)

    @staticmethod
    def _extract_embedded_text(file_path: str) -> str:
        parts: list[str] = []
        with fitz.open(file_path) as doc:
            for page in doc:
                parts.append(page.get_text())
        return "\n".join(parts)

    @staticmethod
    def _ocr_with_gemini(file_path: str) -> str:
        from google import genai

        settings = get_settings()
        api_key = settings.require_gemini_api_key()

        try:
            client = genai.Client(api_key=api_key)
            uploaded = client.files.upload(file=file_path)
            response = client.models.generate_content(
                model=settings.gemini_model,
                contents=[
                    uploaded,
                    "Extract all text from this document verbatim. "
                    "Return only the extracted text, no commentary.",
                ],
            )
            return response.text
        except Exception as exc:
            raise LLMServiceError(
                f"Gemini OCR failed for {file_path}: {exc}"
            ) from exc
