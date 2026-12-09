"""Unified DocumentationClient.

Walks the code_root once, dispatches each file to the matching strategy
via the factory, and exposes the aggregated results.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from infrastructure.extractors.base import SymbolDoc
from infrastructure.extractors.factory import ExtractorFactory
from infrastructure.extractors.sql_schema import SQLSchemaStrategy, TableSchema
from shared.denylist import is_denied


@dataclass
class ExtractionResult:
    symbols: list[SymbolDoc] = field(default_factory=list)
    tables: list[TableSchema] = field(default_factory=list)


class DocumentationClient:
    def __init__(self, factory: ExtractorFactory | None = None) -> None:
        self.factory = factory or ExtractorFactory()

    def extract_all(self, code_root: Path, language: str = "all") -> ExtractionResult:
        # Reset stateful strategies (SQLSchemaStrategy aggregates tables).
        for strat in self.factory.strategies:
            if isinstance(strat, SQLSchemaStrategy):
                strat.reset()

        symbols: list[SymbolDoc] = []
        sql_strat: SQLSchemaStrategy | None = None

        for path in code_root.rglob("*"):
            if not path.is_file() or not self.factory.supports(path):
                continue
            if is_denied(path.relative_to(code_root).as_posix()):
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            strat = self.factory.for_path(path)
            if language != "all" and strat.language != language and not strat.language.startswith(language):
                continue
            symbols.extend(strat.extract(code_root, path, text))
            if isinstance(strat, SQLSchemaStrategy):
                sql_strat = strat

        tables = sql_strat.tables if sql_strat else []
        return ExtractionResult(symbols=symbols, tables=tables)
