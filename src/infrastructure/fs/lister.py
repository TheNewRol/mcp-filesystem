"""Directory listing, finder, and multi-glob."""
from __future__ import annotations

from pathlib import Path

from shared.denylist import is_denied
from shared.paths import resolve_in_workspace, to_workspace_rel


def list_dir(
    workspace_root: Path,
    rel_path: str,
    recursive: bool,
    glob: str | None,
    max_entries: int,
) -> dict:
    base = resolve_in_workspace(workspace_root, rel_path)
    if not base.exists() or not base.is_dir():
        return {"path": rel_path, "entries": [], "truncated": False, "exists": False}

    entries: list[dict] = []
    iterator = base.rglob("*") if recursive else base.iterdir()
    for p in iterator:
        if len(entries) >= max_entries:
            break
        if p.is_symlink():
            continue
        if glob and not p.match(glob):
            continue
        rel = to_workspace_rel(workspace_root, p)
        if is_denied(rel):
            continue
        entries.append({"path": rel, "type": "dir" if p.is_dir() else "file"})
    return {
        "path": rel_path,
        "entries": entries,
        "truncated": len(entries) >= max_entries,
        "exists": True,
    }


def find(
    workspace_root: Path,
    paths: list[str],
    glob: str,
    max_hits: int,
) -> dict:
    hits: list[str] = []
    for base_rel in paths:
        base = resolve_in_workspace(workspace_root, base_rel)
        if not base.exists() or not base.is_dir():
            continue
        for p in base.rglob(glob):
            if p.is_symlink():
                continue
            rel = to_workspace_rel(workspace_root, p)
            if is_denied(rel):
                continue
            hits.append(rel)
            if len(hits) >= max_hits:
                return {"hits": hits, "truncated": True}
    return {"hits": hits, "truncated": False}


def glob_multi(
    workspace_root: Path,
    paths: list[str],
    globs: list[str],
    max_hits: int,
) -> dict:
    return {"results": {g: find(workspace_root, paths, g, max_hits) for g in globs}}
