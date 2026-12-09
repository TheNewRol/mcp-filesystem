from __future__ import annotations
from core.config import Settings
from core.response import Timed, from_exception, ok
from features.snapshot.model import SnapshotRequest
from features.snapshot.use_case import execute


def handle(settings: Settings, paths: list[str], compute_sha256: bool = False) -> dict:
    try:
        with Timed() as t:
            data = execute(settings, SnapshotRequest(paths=paths, compute_sha256=compute_sha256))
        return ok(data, meta=t.meta())
    except Exception as exc:
        return from_exception(exc)
