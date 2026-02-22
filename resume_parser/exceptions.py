class ResumeParserError(Exception):
    """Base exception for resume-parser."""


class FileParsingError(ResumeParserError):
    """Raised when a file cannot be read or parsed."""


class UnsupportedFileTypeError(ResumeParserError):
    """Raised for unrecognised file extensions."""


class ExtractionError(ResumeParserError):
    """Raised when a field extractor fails."""


class LLMServiceError(ResumeParserError):
    """Raised when the Gemini API call fails."""


class SpacyModelError(ResumeParserError):
    """Raised when the spaCy model cannot be loaded."""


class ConfigurationError(ResumeParserError):
    """Raised for missing or invalid configuration."""
