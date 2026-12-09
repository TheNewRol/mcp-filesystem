from __future__ import annotations
from core.config import Settings
from core.response import Timed, from_exception, ok
from features.replace_text.model import ReplaceTextRequest
from features.replace_text.use_case import execute


def handle(settings: Settings, path: str, search: str, replace: str,
           expected_count: int | None = None, expected_sha256: str | None = None,
           encoding: str = "utf-8") -> dict:
    try:
        with Timed() as t:
            data = execute(settings, ReplaceTextRequest(
                path=path, search=search, replace=replace,
                expected_count=expected_count, expected_sha256=expected_sha256,
                encoding=encoding,
            ))
        return ok(data, meta=t.meta())
    except Exception as exc:
        return from_exception(exc)
