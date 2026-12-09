from __future__ import annotations

from pathlib import Path

from core.config import Settings
from features.extract_docstrings.handler import handle as extract_docs_handle
from features.extract_sql_schema.handler import handle as extract_sql_handle


def _settings(root: Path) -> Settings:
    return Settings(workspace_root=root)


def test_extract_docstrings_envelope(tmp_path: Path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "a.py").write_text('def f(x):\n    """doc"""\n    return x\n')
    r = extract_docs_handle(_settings(tmp_path), ["src"])
    assert r["ok"] is True
    assert r["data"]["count"] >= 1
    assert r["data"]["symbols"][0]["symbol"] == "f"
    assert "duration_ms" in r["meta"]


def test_extract_docstrings_rejects_escape(tmp_path: Path):
    r = extract_docs_handle(_settings(tmp_path), ["../etc"])
    assert r["ok"] is False
    assert r["error"]["code"] == "PATH_OUTSIDE_ROOT"


def test_extract_docstrings_rejects_absolute(tmp_path: Path):
    r = extract_docs_handle(_settings(tmp_path), ["/etc"])
    assert r["ok"] is False
    assert r["error"]["code"] == "PATH_OUTSIDE_ROOT"


def test_extract_docstrings_skips_nonexistent(tmp_path: Path):
    r = extract_docs_handle(_settings(tmp_path), ["does/not/exist"])
    assert r["ok"] is True
    assert r["data"]["count"] == 0


def test_extract_sql_schema_with_mermaid(tmp_path: Path):
    (tmp_path / "db").mkdir()
    (tmp_path / "db" / "x.sql").write_text("CREATE TABLE t (id INT);")
    r = extract_sql_handle(_settings(tmp_path), ["db"])
    assert r["ok"] is True
    assert r["data"]["count"] == 1
    assert "mermaid_er" in r["data"]
    assert "erDiagram" in r["data"]["mermaid_er"]


def test_extract_sql_schema_no_mermaid(tmp_path: Path):
    (tmp_path / "db").mkdir()
    r = extract_sql_handle(_settings(tmp_path), ["db"], include_mermaid=False)
    assert r["ok"] is True
    assert r["data"]["count"] == 0
    assert "mermaid_er" not in r["data"]
