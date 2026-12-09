from __future__ import annotations
from core.config import Settings
from core.response import Timed, from_exception, ok
from features.extract_sql_schema.model import ExtractSqlSchemaRequest
from features.extract_sql_schema.use_case import execute


def handle(settings: Settings, paths: list[str], include_mermaid: bool = True) -> dict:
    try:
        with Timed() as t:
            data = execute(settings, ExtractSqlSchemaRequest(
                paths=paths, include_mermaid=include_mermaid,
            ))
        return ok(data, meta=t.meta(count=data["count"]))
    except Exception as exc:
        return from_exception(exc)
