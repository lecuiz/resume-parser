from unittest.mock import MagicMock, patch

import pytest

from resume_parser.exceptions import ConfigurationError, FileParsingError, LLMServiceError
from resume_parser.parsers.pdf_parser import PDFParser


@pytest.fixture
def fake_pdf(tmp_path):
    """Create a dummy .pdf file (content doesn't matter, fitz is mocked)."""
    p = tmp_path / "resume.pdf"
    p.write_bytes(b"%PDF-1.4 fake")
    return str(p)


class TestPDFParserEmbeddedText:
    def test_returns_embedded_text_when_sufficient(self, fake_pdf):
        long_text = "A" * 100

        with patch.object(PDFParser, "_extract_embedded_text", return_value=long_text):
            parser = PDFParser()
            assert parser.parse(fake_pdf) == long_text

    def test_returns_text_at_exact_threshold(self, fake_pdf):
        text = "x" * 50  # exactly at _MIN_TEXT_LENGTH
        with patch.object(PDFParser, "_extract_embedded_text", return_value=text):
            parser = PDFParser()
            assert parser.parse(fake_pdf) == text

    def test_falls_back_to_ocr_when_text_too_short(self, fake_pdf):
        with (
            patch.object(PDFParser, "_extract_embedded_text", return_value="AB"),
            patch.object(PDFParser, "_ocr_with_gemini", return_value="OCR result"),
        ):
            parser = PDFParser()
            assert parser.parse(fake_pdf) == "OCR result"

    def test_falls_back_to_ocr_when_text_is_only_whitespace(self, fake_pdf):
        with (
            patch.object(PDFParser, "_extract_embedded_text", return_value="   \n\n  "),
            patch.object(PDFParser, "_ocr_with_gemini", return_value="OCR result"),
        ):
            parser = PDFParser()
            assert parser.parse(fake_pdf) == "OCR result"

    def test_falls_back_to_ocr_when_text_below_threshold(self, fake_pdf):
        text = "x" * 49  # one below threshold
        with (
            patch.object(PDFParser, "_extract_embedded_text", return_value=text),
            patch.object(PDFParser, "_ocr_with_gemini", return_value="OCR result"),
        ):
            parser = PDFParser()
            assert parser.parse(fake_pdf) == "OCR result"

    # --- Error cases ---

    def test_raises_on_missing_file(self):
        parser = PDFParser()
        with pytest.raises(FileParsingError, match="not found"):
            parser.parse("/no/such/file.pdf")

    def test_raises_on_wrong_extension(self, tmp_path):
        txt_file = tmp_path / "resume.txt"
        txt_file.write_text("hello")
        parser = PDFParser()
        with pytest.raises(FileParsingError, match="Expected a .pdf"):
            parser.parse(str(txt_file))

    def test_raises_on_fitz_error(self, fake_pdf):
        with patch.object(
            PDFParser, "_extract_embedded_text", side_effect=RuntimeError("corrupt")
        ):
            parser = PDFParser()
            with pytest.raises(FileParsingError, match="Failed to read PDF"):
                parser.parse(fake_pdf)


class TestPDFParserOCR:
    def test_ocr_happy_path(self, fake_pdf, settings_with_key):
        mock_response = MagicMock()
        mock_response.text = "Jane Doe\nSoftware Engineer"

        with (
            patch.object(PDFParser, "_extract_embedded_text", return_value=""),
            patch("resume_parser.parsers.pdf_parser.get_settings") as mock_cfg,
            patch("google.genai.Client") as mock_client_cls,
        ):
            mock_cfg.return_value = settings_with_key
            mock_client_cls.return_value.files.upload.return_value = "uploaded_ref"
            mock_client_cls.return_value.models.generate_content.return_value = mock_response

            parser = PDFParser()
            assert parser.parse(fake_pdf) == "Jane Doe\nSoftware Engineer"

    def test_ocr_raises_on_missing_api_key(self, fake_pdf, settings_without_key):
        with (
            patch.object(PDFParser, "_extract_embedded_text", return_value=""),
            patch("resume_parser.parsers.pdf_parser.get_settings") as mock_cfg,
        ):
            mock_cfg.return_value = settings_without_key
            parser = PDFParser()
            with pytest.raises(ConfigurationError, match="GEMINI_API_KEY"):
                parser.parse(fake_pdf)

    def test_ocr_raises_on_api_failure(self, fake_pdf, settings_with_key):
        with (
            patch.object(PDFParser, "_extract_embedded_text", return_value=""),
            patch("resume_parser.parsers.pdf_parser.get_settings") as mock_cfg,
            patch("google.genai.Client") as mock_client_cls,
        ):
            mock_cfg.return_value = settings_with_key
            mock_client_cls.return_value.files.upload.side_effect = RuntimeError(
                "upload failed"
            )
            parser = PDFParser()
            with pytest.raises(LLMServiceError, match="Gemini OCR failed"):
                parser.parse(fake_pdf)
