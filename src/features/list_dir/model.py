from __future__ import annotations
from dataclasses import dataclass


@dataclass
class ListDirRequest:
    path: str
    recursive: bool = False
    glob: str | None = None
    max_entries: int | None = None
