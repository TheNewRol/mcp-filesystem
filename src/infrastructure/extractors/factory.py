"""Factory that picks the right extractor strategy per file extension."""
from __future__ import annotations

from pathlib import Path

from core.errors import ErrorCode, FilesystemError
from infrastructure.extractors.base import DocExtractorStrategy
from infrastructure.extractors.jsdoc import JSDocStrategy
from infrastructure.extractors.phpdoc import PHPDocStrategy
from infrastructure.extractors.python_docstring import PythonDocstringStrategy
from infrastructure.extractors.sql_schema import SQLSchemaStrategy


class ExtractorFactory:
    def __init__(self) -> None:
        self._strategies: list[DocExtractorStrategy] = [
            PythonDocstringStrategy(),
            JSDocStrategy(),
            PHPDocStrategy(),
            SQLSchemaStrategy(),
        ]

    @property
    def strategies(self) -> list[DocExtractorStrategy]:
        return list(self._strategies)

    def for_path(self, path: Path) -> DocExtractorStrategy:
        for strat in self._strategies:
            if strat.supports(path):
                return strat
        raise FilesystemError(
            ErrorCode.UNSUPPORTED_LANGUAGE,
            f"No extractor for {path.suffix}",
        )

    def supports(self, path: Path) -> bool:
        return any(s.supports(path) for s in self._strategies)
