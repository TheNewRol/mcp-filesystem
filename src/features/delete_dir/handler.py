from __future__ import annotations
from core.config import Settings
from core.response import Timed, from_exception, ok
from features.delete_dir.model import DeleteDirRequest
from features.delete_dir.use_case import execute


def handle(settings: Settings, path: str, recursive: bool = False, missing_ok: bool = False) -> dict:
    try:
        with Timed() as t:
            data = execute(settings, DeleteDirRequest(
                path=path, recursive=recursive, missing_ok=missing_ok,
            ))
        return ok(data, meta=t.meta())
    except Exception as exc:
        return from_exception(exc)
