from __future__ import annotations

from infrastructure.search.factory import SearchFactory
from infrastructure.search.python_regex import PythonRegexStrategy


def test_python_always_available():
    assert PythonRegexStrategy().is_available() is True


def test_factory_picks_a_strategy():
    f = SearchFactory()
    strat = f.pick()
    assert strat is not None
    assert strat.is_available()


def test_factory_lists_both_strategies():
    f = SearchFactory()
    names = [s.name for s in f.strategies]
    assert "ripgrep" in names
    assert "python" in names
