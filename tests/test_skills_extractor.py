from unittest.mock import MagicMock, patch

import pytest

from resume_parser.exceptions import (
    ConfigurationError,
    ExtractionError,
    LLMServiceError,
)
from resume_parser.extractors.skills_extractor import SkillsExtractor


def _mock_gemini_response(text: str):
    resp = MagicMock()
    resp.text = text
    return resp


class TestSkillsExtractor:
    def setup_method(self):
        self.extractor = SkillsExtractor()

    # --- Happy paths ---

    def test_extracts_skills_from_valid_response(self, settings_with_key):
        with (
            patch("resume_parser.extractors.skills_extractor.get_settings") as mock_cfg,
            patch("google.genai.Client") as mock_client_cls,
        ):
            mock_cfg.return_value = settings_with_key
            mock_client_cls.return_value.models.generate_content.return_value = (
                _mock_gemini_response('{"skills": ["Python", "Docker", "SQL"]}')
            )
            result = self.extractor.extract("I know Python, Docker, SQL")
            assert result == ["Python", "Docker", "SQL"]

    def test_returns_empty_list_when_no_skills_found(self, settings_with_key):
        with (
            patch("resume_parser.extractors.skills_extractor.get_settings") as mock_cfg,
            patch("google.genai.Client") as mock_client_cls,
        ):
            mock_cfg.return_value = settings_with_key
            mock_client_cls.return_value.models.generate_content.return_value = (
                _mock_gemini_response('{"skills": []}')
            )
            assert self.extractor.extract("No skills here") == []

    def test_returns_single_skill(self, settings_with_key):
        with (
            patch("resume_parser.extractors.skills_extractor.get_settings") as mock_cfg,
            patch("google.genai.Client") as mock_client_cls,
        ):
            mock_cfg.return_value = settings_with_key
            mock_client_cls.return_value.models.generate_content.return_value = (
                _mock_gemini_response('{"skills": ["Python"]}')
            )
            assert self.extractor.extract("I know Python") == ["Python"]

    # --- Error / edge cases ---

    def test_raises_on_empty_text(self):
        with pytest.raises(ExtractionError, match="empty text"):
            self.extractor.extract("")

    def test_raises_on_whitespace_only(self):
        with pytest.raises(ExtractionError, match="empty text"):
            self.extractor.extract("   \n  ")

    def test_raises_on_none_text(self):
        with pytest.raises(ExtractionError):
            self.extractor.extract(None)

    def test_raises_on_missing_api_key(self, settings_without_key):
        with patch("resume_parser.extractors.skills_extractor.get_settings") as mock_cfg:
            mock_cfg.return_value = settings_without_key
            with pytest.raises(ConfigurationError, match="GEMINI_API_KEY"):
                self.extractor.extract("Some resume text")

    def test_raises_on_api_failure(self, settings_with_key):
        with (
            patch("resume_parser.extractors.skills_extractor.get_settings") as mock_cfg,
            patch("google.genai.Client") as mock_client_cls,
        ):
            mock_cfg.return_value = settings_with_key
            mock_client_cls.return_value.models.generate_content.side_effect = (
                RuntimeError("Network error")
            )
            with pytest.raises(LLMServiceError, match="API call failed"):
                self.extractor.extract("Some resume text")

    def test_raises_on_invalid_json_response(self, settings_with_key):
        with (
            patch("resume_parser.extractors.skills_extractor.get_settings") as mock_cfg,
            patch("google.genai.Client") as mock_client_cls,
        ):
            mock_cfg.return_value = settings_with_key
            mock_client_cls.return_value.models.generate_content.return_value = (
                _mock_gemini_response("not valid json at all")
            )
            with pytest.raises(ExtractionError, match="invalid JSON"):
                self.extractor.extract("Some resume text")

    def test_raises_on_wrong_schema(self, settings_with_key):
        with (
            patch("resume_parser.extractors.skills_extractor.get_settings") as mock_cfg,
            patch("google.genai.Client") as mock_client_cls,
        ):
            mock_cfg.return_value = settings_with_key
            mock_client_cls.return_value.models.generate_content.return_value = (
                _mock_gemini_response('{"wrong_field": 123}')
            )
            with pytest.raises(ExtractionError, match="invalid JSON"):
                self.extractor.extract("Some resume text")
