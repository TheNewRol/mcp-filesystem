from __future__ import annotations
from core.config import Settings
from core.response import Timed, from_exception, ok
from features.delete_file.model import DeleteFileRequest
from features.delete_file.use_case import execute


def handle(settings: Settings, path: str, expected_sha256: str | None = None,
           missing_ok: bool = False) -> dict:
    try:
        with Timed() as t:
            data = execute(settings, DeleteFileRequest(
                path=path, expected_sha256=expected_sha256, missing_ok=missing_ok,
            ))
        return ok(data, meta=t.meta())
    except Exception as exc:
        return from_exception(exc)
