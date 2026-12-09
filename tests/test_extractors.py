"""Tests for the extractor strategies and factory."""
from __future__ import annotations

from pathlib import Path

import pytest

from core.errors import ErrorCode, FilesystemError
from infrastructure.extractors.factory import ExtractorFactory
from infrastructure.extractors.jsdoc import JSDocStrategy
from infrastructure.extractors.phpdoc import PHPDocStrategy
from infrastructure.extractors.python_docstring import PythonDocstringStrategy
from infrastructure.extractors.sql_schema import SQLSchemaStrategy, to_mermaid_er


@pytest.mark.parametrize(
    "suffix, expected_cls",
    [
        (".py", PythonDocstringStrategy),
        (".js", JSDocStrategy),
        (".ts", JSDocStrategy),
        (".php", PHPDocStrategy),
        (".sql", SQLSchemaStrategy),
    ],
)
def test_factory_resolves(suffix, expected_cls):
    s = ExtractorFactory().for_path(Path(f"x{suffix}"))
    assert isinstance(s, expected_cls)


def test_factory_rejects_unsupported():
    with pytest.raises(FilesystemError) as exc:
        ExtractorFactory().for_path(Path("x.rs"))
    assert exc.value.code == ErrorCode.UNSUPPORTED_LANGUAGE


def test_python_extractor_happy(tmp_path: Path):
    f = tmp_path / "m.py"
    f.write_text('def hi(a, b):\n    """greet"""\n    return a+b\n')
    strat = PythonDocstringStrategy()
    docs = strat.extract(tmp_path, f, f.read_text())
    assert len(docs) == 1
    assert docs[0].symbol == "hi"
    assert docs[0].params == ["a", "b"]
    assert docs[0].doc == "greet"


def test_sql_extractor_and_mermaid(tmp_path: Path):
    f = tmp_path / "schema.sql"
    f.write_text("CREATE TABLE users (id INT, name VARCHAR(64));")
    strat = SQLSchemaStrategy()
    strat.extract(tmp_path, f, f.read_text())
    assert len(strat.tables) == 1
    assert strat.tables[0].name == "users"
    assert strat.tables[0].columns == ["id", "name"]
    er = to_mermaid_er(strat.tables)
    assert er.startswith("erDiagram")
    assert "users" in er
