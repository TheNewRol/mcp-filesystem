from __future__ import annotations
from core.config import Settings
from core.response import Timed, from_exception, ok
from features.stat_file.model import StatRequest
from features.stat_file.use_case import execute


def handle(settings: Settings, path: str) -> dict:
    try:
        with Timed() as t:
            data = execute(settings, StatRequest(path=path))
        return ok(data, meta=t.meta())
    except Exception as exc:
        return from_exception(exc)
