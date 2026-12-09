from __future__ import annotations
from core.config import Settings
from core.response import Timed, from_exception, ok
from features.read_raw.model import ReadRawRequest
from features.read_raw.use_case import execute


def handle(settings: Settings, path: str, offset: int = 0,
           length: int | None = None, compute_sha256: bool = True) -> dict:
    try:
        with Timed() as t:
            data = execute(settings, ReadRawRequest(path=path, offset=offset,
                                                     length=length,
                                                     compute_sha256=compute_sha256))
        return ok(data, meta=t.meta())
    except Exception as exc:
        return from_exception(exc)
