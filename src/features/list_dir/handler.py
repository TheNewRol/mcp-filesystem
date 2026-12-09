from __future__ import annotations
from core.config import Settings
from core.response import Timed, from_exception, ok
from features.list_dir.model import ListDirRequest
from features.list_dir.use_case import execute


def handle(settings: Settings, path: str, recursive: bool = False,
           glob: str | None = None, max_entries: int | None = None) -> dict:
    try:
        with Timed() as t:
            data = execute(settings, ListDirRequest(path=path, recursive=recursive,
                                                    glob=glob, max_entries=max_entries))
        return ok(data, meta=t.meta(count=len(data.get("entries", [])),
                                    has_more=data.get("truncated", False)))
    except Exception as exc:
        return from_exception(exc)
