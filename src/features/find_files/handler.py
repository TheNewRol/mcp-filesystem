from __future__ import annotations
from core.config import Settings
from core.response import Timed, from_exception, ok
from features.find_files.model import FindRequest
from features.find_files.use_case import execute


def handle(settings: Settings, paths: list[str], glob: str, max_hits: int = 200) -> dict:
    try:
        with Timed() as t:
            data = execute(settings, FindRequest(paths=paths, glob=glob, max_hits=max_hits))
        return ok(data, meta=t.meta(count=len(data.get("hits", []))))
    except Exception as exc:
        return from_exception(exc)
