"""Abstract SearchStrategy."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class SearchHit:
    path: str
    line: int
    col: int
    snippet: str


@dataclass
class SearchRequest:
    workspace_root: Path
    paths: list[str]
    pattern: str
    is_regex: bool = False
    case_mode: str = "smart"  # smart | sensitive | insensitive
    globs: list[str] = field(default_factory=list)
    max_hits: int = 500
    max_file_bytes: int = 1_048_576
    rg_timeout_s: float = 8.0


class SearchStrategy(ABC):
    name: str = ""

    @abstractmethod
    def is_available(self) -> bool: ...

    @abstractmethod
    def search(self, req: SearchRequest) -> dict: ...
