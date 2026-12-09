from __future__ import annotations
from dataclasses import dataclass


@dataclass
class WriteBytesB64Request:
    path: str
    data_base64: str
    expected_sha256: str | None = None
    create: bool = False
