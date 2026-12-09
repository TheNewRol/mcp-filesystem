from __future__ import annotations
from dataclasses import dataclass


@dataclass
class CopyRequest:
    src: str
    dst: str
    overwrite: bool = False
