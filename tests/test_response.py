from __future__ import annotations

from core.errors import ErrorCode, FilesystemError
from core.response import err, from_exception, ok


def test_ok_shape():
    r = ok({"a": 1}, meta={"duration_ms": 5})
    assert r == {"ok": True, "data": {"a": 1}, "error": None, "meta": {"duration_ms": 5}}


def test_ok_defaults():
    r = ok()
    assert r["data"] == {} and r["meta"] == {}


def test_err_shape():
    r = err(ErrorCode.VALIDATION_ERROR, "bad")
    assert r["ok"] is False
    assert r["error"] == {"code": "VALIDATION_ERROR", "message": "bad"}


def test_from_exception_domain():
    r = from_exception(FilesystemError(ErrorCode.PATH_DENIED, "nope"))
    assert r["error"]["code"] == "PATH_DENIED"


def test_from_exception_file_not_found():
    assert from_exception(FileNotFoundError("x"))["error"]["code"] == "NOT_FOUND"


def test_from_exception_permission():
    assert from_exception(PermissionError("x"))["error"]["code"] == "PERMISSION_DENIED"


def test_from_exception_os_error():
    assert from_exception(OSError("x"))["error"]["code"] == "IO_ERROR"


def test_from_exception_value_error():
    assert from_exception(ValueError("x"))["error"]["code"] == "VALIDATION_ERROR"


def test_from_exception_internal():
    assert from_exception(RuntimeError("x"))["error"]["code"] == "INTERNAL_ERROR"
