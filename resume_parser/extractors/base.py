from abc import ABC, abstractmethod
from typing import Any


class FieldExtractor(ABC):
    """Abstract base for extracting a single field from resume text."""

    @abstractmethod
    def extract(self, text: str) -> Any:
        """Return the extracted value from *text*."""
        ...
