from __future__ import annotations
from dataclasses import dataclass


@dataclass
class ReadBytesB64Request:
    path: str
    offset: int = 0
    length: int | None = None
    compute_sha256: bool = True
