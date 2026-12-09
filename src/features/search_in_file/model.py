from __future__ import annotations
from dataclasses import dataclass


@dataclass
class SearchInFileRequest:
    path: str
    pattern: str
    is_regex: bool = False
    case_mode: str = "smart"
    context_before: int = 3
    context_after: int = 3
    max_hits: int = 50
