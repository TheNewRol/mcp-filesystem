from __future__ import annotations
from dataclasses import dataclass


@dataclass
class DeleteDirRequest:
    path: str
    recursive: bool = False
    missing_ok: bool = False
