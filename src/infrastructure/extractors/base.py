"""Strategy interface for documentation/schema extractors."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class SymbolDoc:
    language: str
    file: str
    symbol: str
    signature: str = ""
    params: list[str] = field(default_factory=list)
    doc: str = ""


class DocExtractorStrategy(ABC):
    """Pluggable extractor for a given language/file family."""

    language: str = ""
    extensions: tuple[str, ...] = ()

    def supports(self, path: Path) -> bool:
        return path.suffix.lower() in self.extensions

    @abstractmethod
    def extract(self, code_root: Path, path: Path, text: str) -> list[SymbolDoc]:
        """Return the SymbolDoc entries extracted from `text`."""
