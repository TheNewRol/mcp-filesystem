from __future__ import annotations
from core.config import Settings
from features.snapshot.model import SnapshotRequest
from infrastructure.fs.reader import snapshot


def execute(settings: Settings, req: SnapshotRequest) -> dict:
    return snapshot(settings.workspace_root, req.paths, req.compute_sha256)
