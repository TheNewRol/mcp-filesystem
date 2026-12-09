"""Extractor strategies: pluggable doc/schema extractors per language."""

from infrastructure.extractors.base import DocExtractorStrategy, SymbolDoc
from infrastructure.extractors.client import DocumentationClient, ExtractionResult
from infrastructure.extractors.factory import ExtractorFactory
from infrastructure.extractors.sql_schema import TableSchema, to_mermaid_er

__all__ = [
    "DocExtractorStrategy",
    "SymbolDoc",
    "DocumentationClient",
    "ExtractionResult",
    "ExtractorFactory",
    "TableSchema",
    "to_mermaid_er",
]
