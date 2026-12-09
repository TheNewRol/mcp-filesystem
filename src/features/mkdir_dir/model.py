from __future__ import annotations
from dataclasses import dataclass


@dataclass
class MkdirRequest:
    path: str
    parents: bool = True
    exist_ok: bool = True
