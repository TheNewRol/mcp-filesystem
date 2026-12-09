from __future__ import annotations
from dataclasses import dataclass


@dataclass
class FindRequest:
    paths: list[str]
    glob: str
    max_hits: int = 200
