from __future__ import annotations
from core.config import Settings
from core.response import Timed, from_exception, ok
from features.append_text.model import AppendTextRequest
from features.append_text.use_case import execute


def handle(settings: Settings, path: str, text: str,
           expected_sha256: str | None = None, create: bool = False,
           encoding: str = "utf-8") -> dict:
    try:
        with Timed() as t:
            data = execute(settings, AppendTextRequest(
                path=path, text=text, expected_sha256=expected_sha256,
                create=create, encoding=encoding,
            ))
        return ok(data, meta=t.meta())
    except Exception as exc:
        return from_exception(exc)
