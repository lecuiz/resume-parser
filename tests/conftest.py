import pytest

from resume_parser.config import Settings, get_settings


SAMPLE_RESUME_TEXT = """\
Jane Doe
Software Engineer

Email: jane.doe@gmail.com
Phone: (555) 123-4567

Skills:
- Python
- Machine Learning
- Docker
- React
- SQL

Experience:
Senior Software Engineer at Acme Corp (2020-2024)
- Built ML pipelines using PyTorch and TensorFlow
- Deployed microservices on Kubernetes
"""


@pytest.fixture
def sample_text():
    return SAMPLE_RESUME_TEXT


@pytest.fixture
def settings_with_key(monkeypatch):
    """Provide a Settings instance with a fake API key."""
    monkeypatch.setenv("GEMINI_API_KEY", "fake-key-for-testing")
    get_settings.cache_clear()
    yield Settings(gemini_api_key="fake-key-for-testing")
    get_settings.cache_clear()


@pytest.fixture
def settings_without_key(monkeypatch):
    """Provide a Settings instance with no API key."""
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    get_settings.cache_clear()
    yield Settings(gemini_api_key="")
    get_settings.cache_clear()
