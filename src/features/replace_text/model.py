from __future__ import annotations
from dataclasses import dataclass


@dataclass
class ReplaceTextRequest:
    path: str
    search: str
    replace: str
    expected_count: int | None = None
    expected_sha256: str | None = None
    encoding: str = "utf-8"
