from __future__ import annotations
from dataclasses import dataclass


@dataclass
class AppendTextRequest:
    path: str
    text: str
    expected_sha256: str | None = None
    create: bool = False
    encoding: str = "utf-8"
