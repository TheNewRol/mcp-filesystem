"""Typed error codes and FilesystemError exception."""
from __future__ import annotations


class ErrorCode:
    VALIDATION_ERROR = "VALIDATION_ERROR"
    NOT_FOUND = "NOT_FOUND"
    IO_ERROR = "IO_ERROR"
    PATH_OUTSIDE_ROOT = "PATH_OUTSIDE_ROOT"
    PATH_DENIED = "PATH_DENIED"
    WRITE_NOT_ALLOWED = "WRITE_NOT_ALLOWED"
    CREATE_NOT_ALLOWED = "CREATE_NOT_ALLOWED"
    PERMISSION_DENIED = "PERMISSION_DENIED"
    UNSUPPORTED_LANGUAGE = "UNSUPPORTED_LANGUAGE"
    SHA_MISMATCH = "SHA_MISMATCH"
    LIMIT_EXCEEDED = "LIMIT_EXCEEDED"
    PATCH_FAILED = "PATCH_FAILED"
    INTERNAL_ERROR = "INTERNAL_ERROR"


class FilesystemError(Exception):
    """Domain error carrying a stable code for the response envelope."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message

    def to_dict(self) -> dict:
        return {"code": self.code, "message": self.message}
