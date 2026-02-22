from unittest.mock import MagicMock

import pytest

from resume_parser.coordinator import ResumeExtractor
from resume_parser.exceptions import ExtractionError
from resume_parser.extractors.base import FieldExtractor
from resume_parser.models import ResumeData


def _make_extractor(return_value) -> FieldExtractor:
    ext = MagicMock(spec=FieldExtractor)
    ext.extract.return_value = return_value
    return ext


class TestResumeExtractor:
    # --- Happy paths ---

    def test_extracts_all_fields(self):
        extractors = {
            "name": _make_extractor("Jane Doe"),
            "email": _make_extractor("jane@test.com"),
            "skills": _make_extractor(["Python", "SQL"]),
        }
        result = ResumeExtractor(extractors).extract("resume text")
        assert isinstance(result, ResumeData)
        assert result.name == "Jane Doe"
        assert result.email == "jane@test.com"
        assert result.skills == ["Python", "SQL"]

    def test_passes_full_text_to_each_extractor(self):
        name_ext = _make_extractor("Jane")
        email_ext = _make_extractor("j@x.com")
        skills_ext = _make_extractor([])

        extractors = {"name": name_ext, "email": email_ext, "skills": skills_ext}
        ResumeExtractor(extractors).extract("full resume text here")

        name_ext.extract.assert_called_once_with("full resume text here")
        email_ext.extract.assert_called_once_with("full resume text here")
        skills_ext.extract.assert_called_once_with("full resume text here")

    def test_handles_empty_skills_list(self):
        extractors = {
            "name": _make_extractor("Jane"),
            "email": _make_extractor("j@x.com"),
            "skills": _make_extractor([]),
        }
        result = ResumeExtractor(extractors).extract("text")
        assert result.skills == []

    # --- Error / edge cases ---

    def test_raises_on_missing_required_fields(self):
        with pytest.raises(ValueError, match="Missing extractors"):
            ResumeExtractor({"name": _make_extractor("x")})

    def test_raises_on_empty_extractors(self):
        with pytest.raises(ValueError, match="Missing extractors"):
            ResumeExtractor({})

    def test_raises_on_single_missing_field(self):
        with pytest.raises(ValueError, match="Missing extractors"):
            ResumeExtractor({
                "name": _make_extractor("Jane"),
                "email": _make_extractor("j@x.com"),
            })

    def test_propagates_extraction_error(self):
        failing = MagicMock(spec=FieldExtractor)
        failing.extract.side_effect = ExtractionError("boom")

        extractors = {
            "name": _make_extractor("Jane"),
            "email": failing,
            "skills": _make_extractor([]),
        }
        with pytest.raises(ExtractionError, match="boom"):
            ResumeExtractor(extractors).extract("text")

    def test_collects_unexpected_errors(self):
        failing = MagicMock(spec=FieldExtractor)
        failing.extract.side_effect = TypeError("bad type")

        extractors = {
            "name": _make_extractor("Jane"),
            "email": failing,
            "skills": _make_extractor([]),
        }
        with pytest.raises(ExtractionError, match="One or more fields failed"):
            ResumeExtractor(extractors).extract("text")
