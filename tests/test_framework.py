from unittest.mock import MagicMock, patch

import pytest

from resume_parser.coordinator import ResumeExtractor
from resume_parser.exceptions import FileParsingError, UnsupportedFileTypeError
from resume_parser.extractors.base import FieldExtractor
from resume_parser.framework import ResumeParserFramework
from resume_parser.models import ResumeData
from resume_parser.parsers.base import FileParser


def _make_extractor(return_value) -> FieldExtractor:
    ext = MagicMock(spec=FieldExtractor)
    ext.extract.return_value = return_value
    return ext


def _stub_resume_extractor() -> ResumeExtractor:
    return ResumeExtractor({
        "name": _make_extractor("Jane"),
        "email": _make_extractor("j@x.com"),
        "skills": _make_extractor(["Python"]),
    })


class TestResumeParserFramework:
    # --- Happy paths ---

    def test_parse_resume_with_explicit_parser(self, tmp_path):
        pdf = tmp_path / "r.pdf"
        pdf.write_bytes(b"fake")

        mock_parser = MagicMock(spec=FileParser)
        mock_parser.parse.return_value = "Jane Doe\nj@x.com\nPython"

        fw = ResumeParserFramework(
            extractor=_stub_resume_extractor(),
            parser=mock_parser,
        )
        result = fw.parse_resume(str(pdf))
        assert isinstance(result, ResumeData)
        mock_parser.parse.assert_called_once_with(str(pdf))

    def test_auto_selects_pdf_parser(self, tmp_path):
        pdf = tmp_path / "r.pdf"
        pdf.write_bytes(b"fake")

        fw = ResumeParserFramework(extractor=_stub_resume_extractor())
        with patch("resume_parser.framework.PDFParser.parse", return_value="text"):
            result = fw.parse_resume(str(pdf))
            assert isinstance(result, ResumeData)

    def test_auto_selects_word_parser_for_docx(self, tmp_path):
        docx = tmp_path / "r.docx"
        docx.write_bytes(b"fake")

        fw = ResumeParserFramework(extractor=_stub_resume_extractor())
        with patch("resume_parser.framework.WordParser.parse", return_value="text"):
            result = fw.parse_resume(str(docx))
            assert isinstance(result, ResumeData)

    def test_auto_selects_word_parser_for_doc(self, tmp_path):
        doc = tmp_path / "r.doc"
        doc.write_bytes(b"fake")

        fw = ResumeParserFramework(extractor=_stub_resume_extractor())
        with patch("resume_parser.framework.WordParser.parse", return_value="text"):
            result = fw.parse_resume(str(doc))
            assert isinstance(result, ResumeData)

    def test_returns_complete_resume_data(self, tmp_path):
        pdf = tmp_path / "r.pdf"
        pdf.write_bytes(b"fake")

        mock_parser = MagicMock(spec=FileParser)
        mock_parser.parse.return_value = "resume content"

        fw = ResumeParserFramework(
            extractor=_stub_resume_extractor(),
            parser=mock_parser,
        )
        result = fw.parse_resume(str(pdf))
        assert result.name == "Jane"
        assert result.email == "j@x.com"
        assert result.skills == ["Python"]

    # --- Error / edge cases ---

    def test_raises_on_unsupported_file_type(self, tmp_path):
        txt = tmp_path / "r.txt"
        txt.write_text("hello")

        fw = ResumeParserFramework(extractor=_stub_resume_extractor())
        with pytest.raises(UnsupportedFileTypeError, match=".txt"):
            fw.parse_resume(str(txt))

    def test_raises_on_missing_file(self):
        fw = ResumeParserFramework(extractor=_stub_resume_extractor())
        with pytest.raises(FileParsingError, match="File not found"):
            fw.parse_resume("/nonexistent/resume.pdf")

    def test_raises_on_file_with_no_extension(self, tmp_path):
        no_ext = tmp_path / "resume"
        no_ext.write_text("hello")

        fw = ResumeParserFramework(extractor=_stub_resume_extractor())
        with pytest.raises(UnsupportedFileTypeError):
            fw.parse_resume(str(no_ext))

    def test_case_insensitive_suffix(self, tmp_path):
        pdf = tmp_path / "r.PDF"
        pdf.write_bytes(b"fake")

        fw = ResumeParserFramework(extractor=_stub_resume_extractor())
        with patch("resume_parser.framework.PDFParser.parse", return_value="text"):
            result = fw.parse_resume(str(pdf))
            assert isinstance(result, ResumeData)
