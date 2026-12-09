from __future__ import annotations
from dataclasses import dataclass


@dataclass
class ReadLinesRequest:
    path: str
    start_line: int = 1
    line_count: int = 200
    include_line_numbers: bool = False
    compute_sha256: bool = True
