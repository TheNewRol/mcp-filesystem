from __future__ import annotations
from core.config import Settings
from core.response import Timed, from_exception, ok
from features.search_in_file.model import SearchInFileRequest
from features.search_in_file.use_case import execute


def handle(settings: Settings, path: str, pattern: str,
           is_regex: bool = False, case_mode: str = "smart",
           context_before: int = 3, context_after: int = 3,
           max_hits: int = 50) -> dict:
    try:
        with Timed() as t:
            data = execute(settings, SearchInFileRequest(
                path=path, pattern=pattern, is_regex=is_regex, case_mode=case_mode,
                context_before=context_before, context_after=context_after,
                max_hits=max_hits,
            ))
        return ok(data, meta=t.meta(count=len(data.get("hits", []))))
    except Exception as exc:
        return from_exception(exc)
