from __future__ import annotations
from dataclasses import dataclass


@dataclass
class GlobMultiRequest:
    paths: list[str]
    globs: list[str]
    max_hits: int = 500
