"""Factory selecting ripgrep if available, falling back to python regex."""
from __future__ import annotations

from infrastructure.search.base import SearchStrategy
from infrastructure.search.python_regex import PythonRegexStrategy
from infrastructure.search.ripgrep import RipgrepStrategy


class SearchFactory:
    def __init__(self) -> None:
        self._strategies: list[SearchStrategy] = [RipgrepStrategy(), PythonRegexStrategy()]

    @property
    def strategies(self) -> list[SearchStrategy]:
        return list(self._strategies)

    def pick(self) -> SearchStrategy:
        for s in self._strategies:
            if s.is_available():
                return s
        # PythonRegexStrategy is always available; this is defensive.
        return self._strategies[-1]
