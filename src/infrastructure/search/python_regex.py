"""Pure-Python regex search strategy."""
from __future__ import annotations

import re
from dataclasses import asdict
from pathlib import Path

from core.errors import ErrorCode, FilesystemError
from infrastructure.search.base import (
    SearchHit,
    SearchRequest,
    SearchStrategy,
)
from shared.denylist import is_denied
from shared.paths import resolve_in_workspace, to_workspace_rel


def _compile(pattern: str, is_regex: bool, case_mode: str) -> re.Pattern:
    flags = 0
    if case_mode == "insensitive" or (case_mode == "smart" and pattern.lower() == pattern):
        flags |= re.IGNORECASE
    try:
        return re.compile(pattern if is_regex else re.escape(pattern), flags)
    except re.error as e:
        raise FilesystemError(
            ErrorCode.VALIDATION_ERROR,
            f"Invalid regex: {e}. If you want literal search, set is_regex=false.",
        ) from e


class PythonRegexStrategy(SearchStrategy):
    name = "python"

    def is_available(self) -> bool:
        return True

    def search(self, req: SearchRequest) -> dict:
        rx = _compile(req.pattern, req.is_regex, req.case_mode)
        hits: list[SearchHit] = []
        max_snippet = 300
        for rel_base in req.paths:
            base = resolve_in_workspace(req.workspace_root, rel_base)
            if not base.exists():
                continue
            for g in req.globs or ["*"]:
                for fp in base.rglob(g):
                    if fp.is_symlink() or not fp.is_file():
                        continue
                    rel = to_workspace_rel(req.workspace_root, fp)
                    if is_denied(rel):
                        continue
                    try:
                        if fp.stat().st_size > req.max_file_bytes:
                            continue
                        content = fp.read_text(encoding="utf-8", errors="replace")
                    except OSError:
                        continue
                    for ln, line in enumerate(content.splitlines(), start=1):
                        m = rx.search(line)
                        if not m:
                            continue
                        hits.append(
                            SearchHit(
                                path=rel,
                                line=ln,
                                col=m.start() + 1,
                                snippet=line[:max_snippet],
                            )
                        )
                        if len(hits) >= req.max_hits:
                            return {
                                "hits": [asdict(h) for h in hits],
                                "truncated": True,
                                "backend": self.name,
                            }
        return {
            "hits": [asdict(h) for h in hits],
            "truncated": False,
            "backend": self.name,
        }
