from __future__ import annotations
from core.config import Settings
from core.response import Timed, from_exception, ok
from features.read_lines.model import ReadLinesRequest
from features.read_lines.use_case import execute


def handle(settings: Settings, path: str, start_line: int = 1, line_count: int = 200,
           include_line_numbers: bool = False, compute_sha256: bool = True) -> dict:
    try:
        with Timed() as t:
            data = execute(settings, ReadLinesRequest(path=path, start_line=start_line,
                                                       line_count=line_count,
                                                       include_line_numbers=include_line_numbers,
                                                       compute_sha256=compute_sha256))
        return ok(data, meta=t.meta())
    except Exception as exc:
        return from_exception(exc)
