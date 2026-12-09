from __future__ import annotations
from dataclasses import dataclass


@dataclass
class SnapshotRequest:
    paths: list[str]
    compute_sha256: bool = False
