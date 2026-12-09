"""Unified SearchClient that orchestrates the selected strategy."""
from __future__ import annotations

from core.errors import FilesystemError
from infrastructure.search.base import SearchRequest
from infrastructure.search.factory import SearchFactory
from infrastructure.search.python_regex import PythonRegexStrategy


class SearchClient:
    def __init__(self, factory: SearchFactory | None = None) -> None:
        self.factory = factory or SearchFactory()
        self._fallback = PythonRegexStrategy()

    def search(self, req: SearchRequest) -> dict:
        strat = self.factory.pick()
        try:
            return strat.search(req)
        except FilesystemError:
            raise
        except Exception:
            # Graceful fallback to the pure-Python backend on unexpected errors.
            return self._fallback.search(req)
