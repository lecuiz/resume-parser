import pytest

from resume_parser.config import Settings, get_settings
from resume_parser.exceptions import ConfigurationError


class TestSettings:
    def test_defaults(self):
        s = Settings(gemini_api_key="", gemini_model="gemini-2.5-flash")
        assert s.gemini_api_key == ""
        assert s.gemini_model == "gemini-2.5-flash"

    def test_require_gemini_api_key_present(self):
        s = Settings(gemini_api_key="real-key")
        assert s.require_gemini_api_key() == "real-key"

    def test_require_gemini_api_key_missing(self):
        s = Settings(gemini_api_key="")
        with pytest.raises(ConfigurationError, match="GEMINI_API_KEY is not set"):
            s.require_gemini_api_key()


class TestGetSettings:
    def test_returns_settings(self, monkeypatch):
        monkeypatch.delenv("GEMINI_API_KEY", raising=False)
        get_settings.cache_clear()
        s = get_settings()
        assert isinstance(s, Settings)
        get_settings.cache_clear()

    def test_caches_result(self, monkeypatch):
        monkeypatch.delenv("GEMINI_API_KEY", raising=False)
        get_settings.cache_clear()
        assert get_settings() is get_settings()
        get_settings.cache_clear()
