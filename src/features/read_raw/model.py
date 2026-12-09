from __future__ import annotations
from dataclasses import dataclass


@dataclass
class ReadRawRequest:
    path: str
    offset: int = 0
    length: int | None = None
    compute_sha256: bool = True
