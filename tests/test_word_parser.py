from unittest.mock import MagicMock, patch

import pytest

from resume_parser.exceptions import FileParsingError
from resume_parser.parsers.word_parser import WordParser


@pytest.fixture
def fake_docx(tmp_path):
    p = tmp_path / "resume.docx"
    p.write_bytes(b"PK fake docx")
    return str(p)


class TestWordParser:
    # --- Happy paths ---

    def test_extracts_text_from_paragraphs(self, fake_docx):
        mock_para_1 = MagicMock()
        mock_para_1.text = "Jane Doe"
        mock_para_2 = MagicMock()
        mock_para_2.text = "Software Engineer"

        mock_doc = MagicMock()
        mock_doc.paragraphs = [mock_para_1, mock_para_2]

        with patch("resume_parser.parsers.word_parser.Document", return_value=mock_doc):
            parser = WordParser()
            assert parser.parse(fake_docx) == "Jane Doe\nSoftware Engineer"

    def test_returns_empty_string_for_empty_document(self, fake_docx):
        mock_doc = MagicMock()
        mock_doc.paragraphs = []

        with patch("resume_parser.parsers.word_parser.Document", return_value=mock_doc):
            parser = WordParser()
            assert parser.parse(fake_docx) == ""

    def test_accepts_doc_extension(self, tmp_path):
        doc_file = tmp_path / "resume.doc"
        doc_file.write_bytes(b"fake doc")

        mock_doc = MagicMock()
        mock_doc.paragraphs = []

        with patch("resume_parser.parsers.word_parser.Document", return_value=mock_doc):
            parser = WordParser()
            assert parser.parse(str(doc_file)) == ""

    # --- Error / edge cases ---

    def test_raises_on_missing_file(self):
        parser = WordParser()
        with pytest.raises(FileParsingError, match="not found"):
            parser.parse("/no/such/file.docx")

    def test_raises_on_wrong_extension(self, tmp_path):
        txt_file = tmp_path / "resume.txt"
        txt_file.write_text("hello")
        parser = WordParser()
        with pytest.raises(FileParsingError, match="Expected a .docx"):
            parser.parse(str(txt_file))

    def test_raises_on_corrupt_file(self, fake_docx):
        with patch(
            "resume_parser.parsers.word_parser.Document",
            side_effect=Exception("Bad ZIP file"),
        ):
            parser = WordParser()
            with pytest.raises(FileParsingError, match="Failed to read Word document"):
                parser.parse(fake_docx)
