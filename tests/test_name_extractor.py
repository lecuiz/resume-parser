from unittest.mock import MagicMock, patch

import pytest

from resume_parser.exceptions import (
    ConfigurationError,
    ExtractionError,
    LLMServiceError,
    SpacyModelError,
)
from resume_parser.extractors.name_extractor import NameExtractor


def _mock_spacy_doc(entities: list[tuple[str, str]]):
    """Build a mock spaCy Doc with the given (text, label) entity pairs."""
    ents = []
    for text, label in entities:
        ent = MagicMock()
        ent.text = text
        ent.label_ = label
        ents.append(ent)
    doc = MagicMock()
    doc.ents = ents
    nlp = MagicMock(return_value=doc)
    return nlp


class TestNameExtractorSpacy:
    def setup_method(self):
        self.extractor = NameExtractor()

    def test_extracts_name_via_spacy(self):
        nlp = _mock_spacy_doc([("Jane Doe", "PERSON")])
        with patch("spacy.load", return_value=nlp):
            assert self.extractor.extract("Jane Doe\njane@test.com") == "Jane Doe"

    def test_returns_first_person_entity_when_multiple(self):
        nlp = _mock_spacy_doc([("Jane Doe", "PERSON"), ("Bob Smith", "PERSON")])
        with patch("spacy.load", return_value=nlp):
            assert self.extractor.extract("Jane Doe and Bob Smith") == "Jane Doe"

    def test_skips_non_person_entities(self, settings_with_key):
        nlp = _mock_spacy_doc([("Acme Corp", "ORG"), ("New York", "GPE")])
        mock_response = MagicMock()
        mock_response.text = "  Jane Doe  "

        with (
            patch("spacy.load", return_value=nlp),
            patch("resume_parser.extractors.name_extractor.get_settings") as mock_cfg,
            patch("google.genai.Client") as mock_client_cls,
        ):
            mock_cfg.return_value = settings_with_key
            mock_client_cls.return_value.models.generate_content.return_value = mock_response
            assert self.extractor.extract("Acme Corp in New York") == "Jane Doe"

    def test_falls_back_to_gemini_when_no_person_entity(self, settings_with_key):
        nlp = _mock_spacy_doc([])
        mock_response = MagicMock()
        mock_response.text = "  Jane Doe  "

        with (
            patch("spacy.load", return_value=nlp),
            patch("resume_parser.extractors.name_extractor.get_settings") as mock_cfg,
            patch("google.genai.Client") as mock_client_cls,
        ):
            mock_cfg.return_value = settings_with_key
            mock_client_cls.return_value.models.generate_content.return_value = mock_response
            assert self.extractor.extract("Some resume text") == "Jane Doe"

    # --- Error cases ---

    def test_raises_on_empty_text(self):
        with pytest.raises(ExtractionError, match="empty text"):
            self.extractor.extract("")

    def test_raises_on_whitespace_only(self):
        with pytest.raises(ExtractionError, match="empty text"):
            self.extractor.extract("   \n\t  ")

    def test_raises_on_none_text(self):
        with pytest.raises(ExtractionError):
            self.extractor.extract(None)

    def test_raises_spacy_model_not_found(self):
        with patch("spacy.load", side_effect=OSError("model not found")):
            with pytest.raises(SpacyModelError, match="en_core_web_sm"):
                self.extractor.extract("Jane Doe")


class TestNameExtractorGeminiFallback:
    def setup_method(self):
        self.extractor = NameExtractor()

    def test_gemini_api_error_raises_llm_service_error(self, settings_with_key):
        nlp = _mock_spacy_doc([])

        with (
            patch("spacy.load", return_value=nlp),
            patch("resume_parser.extractors.name_extractor.get_settings") as mock_cfg,
            patch("google.genai.Client") as mock_client_cls,
        ):
            mock_cfg.return_value = settings_with_key
            mock_client_cls.return_value.models.generate_content.side_effect = (
                RuntimeError("API timeout")
            )
            with pytest.raises(LLMServiceError, match="Gemini name extraction failed"):
                self.extractor.extract("Some text")

    def test_gemini_fallback_raises_on_missing_api_key(self, settings_without_key):
        nlp = _mock_spacy_doc([])

        with (
            patch("spacy.load", return_value=nlp),
            patch("resume_parser.extractors.name_extractor.get_settings") as mock_cfg,
        ):
            mock_cfg.return_value = settings_without_key
            with pytest.raises(ConfigurationError, match="GEMINI_API_KEY"):
                self.extractor.extract("Some text")
