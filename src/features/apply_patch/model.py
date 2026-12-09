from __future__ import annotations
from dataclasses import dataclass


@dataclass
class ApplyPatchRequest:
    path: str
    unified_diff: str
    expected_sha256: str
    create_if_missing: bool = False
    dry_run: bool = False
