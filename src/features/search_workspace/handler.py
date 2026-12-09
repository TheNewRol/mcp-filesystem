from __future__ import annotations
from core.config import Settings
from core.response import Timed, from_exception, ok
from features.search_workspace.model import SearchWorkspaceRequest
from features.search_workspace.use_case import execute


def handle(settings: Settings, paths: list[str], pattern: str,
           is_regex: bool = False, case_mode: str = "smart",
           globs: list[str] | None = None, max_hits: int | None = None) -> dict:
    try:
        with Timed() as t:
            data = execute(settings, SearchWorkspaceRequest(
                paths=paths, pattern=pattern, is_regex=is_regex,
                case_mode=case_mode, globs=globs, max_hits=max_hits,
            ))
        return ok(data, meta=t.meta(count=len(data.get("hits", [])), backend=data.get("backend")))
    except Exception as exc:
        return from_exception(exc)
