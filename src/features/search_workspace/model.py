from __future__ import annotations
from dataclasses import dataclass, field


@dataclass
class SearchWorkspaceRequest:
    paths: list[str]
    pattern: str
    is_regex: bool = False
    case_mode: str = "smart"
    globs: list[str] | None = None
    max_hits: int | None = None
