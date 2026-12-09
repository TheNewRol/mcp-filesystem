"""Write/create allowlist matching against CSV-prefixed env vars."""
from __future__ import annotations

from core.errors import ErrorCode, FilesystemError
from shared.denylist import is_denied
from shared.paths import norm_rel


def _is_under_any(rel: str, prefixes: tuple[str, ...]) -> bool:
    if not prefixes:
        return False
    for raw in prefixes:
        prefix = norm_rel(raw).rstrip("/")
        if prefix in ("", "."):
            return True
        if rel == prefix or rel.startswith(prefix + "/"):
            return True
    return False


def ensure_not_denied(rel_path: str) -> None:
    rel = norm_rel(rel_path)
    if is_denied(rel):
        raise FilesystemError(ErrorCode.PATH_DENIED, f"Path is denied by policy: {rel}")


def ensure_write_allowed(rel_path: str, allowlist: tuple[str, ...]) -> None:
    rel = norm_rel(rel_path)
    ensure_not_denied(rel)
    if not _is_under_any(rel, allowlist):
        raise FilesystemError(
            ErrorCode.WRITE_NOT_ALLOWED,
            f"Write not allowed for this path: {rel}",
        )


def ensure_create_allowed(rel_path: str, allowlist: tuple[str, ...]) -> None:
    rel = norm_rel(rel_path)
    ensure_not_denied(rel)
    if not _is_under_any(rel, allowlist):
        raise FilesystemError(
            ErrorCode.CREATE_NOT_ALLOWED,
            f"Create not allowed for this path: {rel}",
        )
