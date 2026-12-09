"""Standard response envelope: {ok, data, error, meta}."""
from __future__ import annotations

import time
from typing import Any

from core.errors import ErrorCode, FilesystemError


def ok(data: Any = None, meta: dict | None = None) -> dict:
    return {
        "ok": True,
        "data": data if data is not None else {},
        "error": None,
        "meta": meta or {},
    }


def err(code: str, message: str, meta: dict | None = None) -> dict:
    return {
        "ok": False,
        "data": None,
        "error": {"code": code, "message": message},
        "meta": meta or {},
    }


def from_exception(exc: BaseException, meta: dict | None = None) -> dict:
    if isinstance(exc, FilesystemError):
        return err(exc.code, exc.message, meta)
    if isinstance(exc, FileNotFoundError):
        return err(ErrorCode.NOT_FOUND, str(exc), meta)
    if isinstance(exc, PermissionError):
        return err(ErrorCode.PERMISSION_DENIED, str(exc), meta)
    if isinstance(exc, OSError):
        return err(ErrorCode.IO_ERROR, str(exc), meta)
    if isinstance(exc, ValueError):
        return err(ErrorCode.VALIDATION_ERROR, str(exc), meta)
    return err(ErrorCode.INTERNAL_ERROR, f"{type(exc).__name__}: {exc}", meta)


class Timed:
    """Context manager that produces a meta dict with duration_ms."""

    def __enter__(self) -> "Timed":
        self._t0 = time.perf_counter()
        return self

    def __exit__(self, *_exc) -> None:
        self.duration_ms = round((time.perf_counter() - self._t0) * 1000, 2)

    def meta(self, **extra: Any) -> dict:
        return {"duration_ms": getattr(self, "duration_ms", 0.0), **extra}
