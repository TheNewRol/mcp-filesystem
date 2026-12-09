from __future__ import annotations
from core.config import Settings
from core.response import Timed, from_exception, ok
from features.write_bytes_base64.model import WriteBytesB64Request
from features.write_bytes_base64.use_case import execute


def handle(settings: Settings, path: str, data_base64: str,
           expected_sha256: str | None = None, create: bool = False) -> dict:
    try:
        with Timed() as t:
            data = execute(settings, WriteBytesB64Request(
                path=path, data_base64=data_base64,
                expected_sha256=expected_sha256, create=create,
            ))
        return ok(data, meta=t.meta())
    except Exception as exc:
        return from_exception(exc)
