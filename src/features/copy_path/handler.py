from __future__ import annotations
from core.config import Settings
from core.response import Timed, from_exception, ok
from features.copy_path.model import CopyRequest
from features.copy_path.use_case import execute


def handle(settings: Settings, src: str, dst: str, overwrite: bool = False) -> dict:
    try:
        with Timed() as t:
            data = execute(settings, CopyRequest(src=src, dst=dst, overwrite=overwrite))
        return ok(data, meta=t.meta())
    except Exception as exc:
        return from_exception(exc)
