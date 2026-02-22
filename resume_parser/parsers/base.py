from abc import ABC, abstractmethod


class FileParser(ABC):
    """Abstract base for converting a file into plain text."""

    @abstractmethod
    def parse(self, file_path: str) -> str:
        """Return the full text content of the file at *file_path*."""
        ...
