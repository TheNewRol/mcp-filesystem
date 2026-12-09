"""Path normalization and workspace-bound resolution."""
from __future__ import annotations

from pathlib import Path

from core.errors import ErrorCode, FilesystemError


def norm_rel(rel_path: str) -> str:
    """Normalize a relative path: forward slashes, strip leading './'."""
    rel_path = rel_path.replace("\\", "/").strip()
    while rel_path.startswith("./"):
        rel_path = rel_path[2:]
    if rel_path == ".":
        return ""
    return rel_path


def is_workspace_root(rel_path: str) -> bool:
    return norm_rel(rel_path) == ""


def resolve_in_workspace(workspace_root: Path, rel_path: str) -> Path:
    """Resolve `rel_path` against `workspace_root` and assert it stays inside.

    Raises FilesystemError on absolute paths, drive letters, or escapes via
    `..` / symlinks.
    """
    rel = norm_rel(rel_path)
    if rel.startswith("/") or ":" in rel:
        raise FilesystemError(
            ErrorCode.PATH_OUTSIDE_ROOT, "Absolute paths are not allowed."
        )
    candidate = (workspace_root / rel).resolve()
    try:
        candidate.relative_to(workspace_root)
    except ValueError as e:
        raise FilesystemError(
            ErrorCode.PATH_OUTSIDE_ROOT, "Path escapes workspace root."
        ) from e
    return candidate


def to_workspace_rel(workspace_root: Path, candidate: Path) -> str:
    """Return a normalized POSIX-style relative path from workspace root."""
    return str(candidate.relative_to(workspace_root)).replace("\\", "/")
