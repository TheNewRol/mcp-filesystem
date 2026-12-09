"""search_workspace default-glob fix: must see .php and other non-Python files."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from features.search_workspace import use_case
from features.search_workspace.model import SearchWorkspaceRequest


@dataclass(frozen=True)
class _Settings:
    workspace_root: Path
    search_max_hits: int = 20
    search_max_file_bytes: int = 1_048_576
    rg_timeout_s: float = 8.0


def test_search_without_globs_finds_php(tmp_path: Path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "helper.php").write_text(
        "<?php function rewriteContentImageIds() {}\n", encoding="utf-8"
    )
    settings = _Settings(workspace_root=tmp_path)
    req = SearchWorkspaceRequest(paths=["src"], pattern="rewriteContentImageIds")
    res = use_case.execute(settings, req)  # type: ignore[arg-type]
    paths = [h["path"] for h in res["hits"]]
    assert any(p.endswith("helper.php") for p in paths), res


def test_search_with_explicit_globs_still_filters(tmp_path: Path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "helper.php").write_text("needle\n", encoding="utf-8")
    (tmp_path / "src" / "note.md").write_text("needle\n", encoding="utf-8")
    settings = _Settings(workspace_root=tmp_path)
    req = SearchWorkspaceRequest(paths=["src"], pattern="needle", globs=["*.md"])
    res = use_case.execute(settings, req)  # type: ignore[arg-type]
    paths = [h["path"] for h in res["hits"]]
    assert all(p.endswith(".md") for p in paths), res
    assert paths, res
