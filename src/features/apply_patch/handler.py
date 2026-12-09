from __future__ import annotations
from core.config import Settings
from core.response import Timed, from_exception, ok
from features.apply_patch.model import ApplyPatchRequest
from features.apply_patch.use_case import execute


def handle(settings: Settings, path: str, unified_diff: str, expected_sha256: str,
           create_if_missing: bool = False, dry_run: bool = False) -> dict:
    try:
        with Timed() as t:
            data = execute(settings, ApplyPatchRequest(
                path=path, unified_diff=unified_diff, expected_sha256=expected_sha256,
                create_if_missing=create_if_missing, dry_run=dry_run,
            ))
        return ok(data, meta=t.meta())
    except Exception as exc:
        return from_exception(exc)
