from __future__ import annotations
from dataclasses import dataclass


@dataclass
class InfoResponse:
    workspace_root: str
    read_max_bytes: int
    search_max_hits: int
    search_max_file_bytes: int
    write_max_bytes: int
    list_max_entries: int
    rg_timeout_s: float
    write_allowlist: list[str]
    create_allowlist: list[str]
