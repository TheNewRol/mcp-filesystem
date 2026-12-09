from __future__ import annotations
from core.config import Settings
from core.response import Timed, from_exception, ok
from features.mkdir_dir.model import MkdirRequest
from features.mkdir_dir.use_case import execute


def handle(settings: Settings, path: str, parents: bool = True, exist_ok: bool = True) -> dict:
    try:
        with Timed() as t:
            data = execute(settings, MkdirRequest(path=path, parents=parents, exist_ok=exist_ok))
        return ok(data, meta=t.meta())
    except Exception as exc:
        return from_exception(exc)
