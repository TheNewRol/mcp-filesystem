from __future__ import annotations

from dataclasses import asdict

from core.config import Settings
from core.response import Timed, from_exception, ok
from features.info.use_case import execute


def handle(settings: Settings) -> dict:
    try:
        with Timed() as t:
            resp = execute(settings)
        return ok(asdict(resp), meta=t.meta())
    except Exception as exc:
        return from_exception(exc)
