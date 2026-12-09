from __future__ import annotations
from core.config import Settings
from core.response import Timed, from_exception, ok
from features.extract_docstrings.model import ExtractDocstringsRequest
from features.extract_docstrings.use_case import execute


def handle(settings: Settings, paths: list[str], language: str = "all") -> dict:
    try:
        with Timed() as t:
            data = execute(settings, ExtractDocstringsRequest(paths=paths, language=language))
        return ok(data, meta=t.meta(count=data["count"]))
    except Exception as exc:
        return from_exception(exc)
