from __future__ import annotations

import re

from core.config import Settings
from core.errors import ErrorCode, FilesystemError
from features.search_in_file.model import SearchInFileRequest
from infrastructure.fs.reader import read_raw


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


def execute(settings: Settings, req: SearchInFileRequest) -> dict:
    raw = read_raw(settings.workspace_root, req.path, 0, settings.read_max_bytes,
                   compute_sha256=False, read_max_bytes=settings.read_max_bytes)
    if not raw.get("exists", False):
        raise FilesystemError(ErrorCode.NOT_FOUND, f"File not found: {req.path}")

    text = raw.get("text", "") or ""
    lines = text.splitlines()
    rx = _compile(req.pattern, req.is_regex, req.case_mode)

    hits: list[dict] = []
    for i, line in enumerate(lines, start=1):
        m = rx.search(line)
        if not m:
            continue
        start = max(1, i - req.context_before)
        end = min(len(lines), i + req.context_after)
        hits.append({
            "path": req.path,
            "line": i,
            "col": m.start() + 1,
            "snippet": line[:300],
            "context": lines[start - 1:end],
        })
        if len(hits) >= req.max_hits:
            break
    return {"hits": hits, "truncated": len(hits) >= req.max_hits}
