from __future__ import annotations
from dataclasses import dataclass


@dataclass
class MoveRequest:
    src: str
    dst: str
    overwrite: bool = False
