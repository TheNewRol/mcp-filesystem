from __future__ import annotations
from dataclasses import dataclass


@dataclass
class DeleteFileRequest:
    path: str
    expected_sha256: str | None = None
    missing_ok: bool = False
