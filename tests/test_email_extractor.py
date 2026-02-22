import pytest

from resume_parser.exceptions import ExtractionError
from resume_parser.extractors.email_extractor import EmailExtractor


class TestEmailExtractor:
    def setup_method(self):
        self.extractor = EmailExtractor()

    # --- Happy paths ---

    def test_extracts_standard_email(self):
        assert self.extractor.extract("Contact: jane@example.com") == "jane@example.com"

    def test_extracts_email_with_plus(self):
        assert self.extractor.extract("Email: jane+work@gmail.com ok") == "jane+work@gmail.com"

    def test_extracts_first_email_when_multiple(self):
        text = "jane@a.com and bob@b.com"
        assert self.extractor.extract(text) == "jane@a.com"

    def test_extracts_email_from_realistic_resume(self):
        text = (
            "Jane Doe\nSoftware Engineer\n\n"
            "Email: jane.doe@company.co.uk | Phone: 555-1234\n"
            "Skills: Python, Docker"
        )
        assert self.extractor.extract(text) == "jane.doe@company.co.uk"

    # --- Edge cases ---

    def test_email_with_subdomain(self):
        assert self.extractor.extract("user@mail.sub.domain.org") == "user@mail.sub.domain.org"

    def test_email_at_start_of_text(self):
        assert self.extractor.extract("alice@test.com is my email") == "alice@test.com"

    def test_email_at_end_of_text(self):
        assert self.extractor.extract("reach me at alice@test.com") == "alice@test.com"

    def test_email_with_dots_and_dashes(self):
        assert self.extractor.extract("a.b-c@x-y.com") == "a.b-c@x-y.com"

    def test_returns_empty_when_no_email(self):
        assert self.extractor.extract("No email here") == ""

    def test_returns_empty_for_almost_email(self):
        assert self.extractor.extract("user@") == ""
        assert self.extractor.extract("@domain.com") == ""

    def test_raises_on_empty_text(self):
        with pytest.raises(ExtractionError, match="empty text"):
            self.extractor.extract("")

    def test_raises_on_whitespace_only(self):
        with pytest.raises(ExtractionError, match="empty text"):
            self.extractor.extract("   \n  ")

    def test_raises_on_none_text(self):
        with pytest.raises(ExtractionError):
            self.extractor.extract(None)
