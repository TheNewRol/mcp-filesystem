from __future__ import annotations
from core.config import Settings
from core.response import Timed, from_exception, ok
from features.glob_multi.model import GlobMultiRequest
from features.glob_multi.use_case import execute


def handle(settings: Settings, paths: list[str], globs: list[str], max_hits: int = 500) -> dict:
    try:
        with Timed() as t:
            data = execute(settings, GlobMultiRequest(paths=paths, globs=globs, max_hits=max_hits))
        return ok(data, meta=t.meta())
    except Exception as exc:
        return from_exception(exc)
