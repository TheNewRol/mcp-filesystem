from __future__ import annotations
from core.config import Settings
from core.response import Timed, from_exception, ok
from features.move_path.model import MoveRequest
from features.move_path.use_case import execute


def handle(settings: Settings, src: str, dst: str, overwrite: bool = False) -> dict:
    try:
        with Timed() as t:
            data = execute(settings, MoveRequest(src=src, dst=dst, overwrite=overwrite))
        return ok(data, meta=t.meta())
    except Exception as exc:
        return from_exception(exc)
