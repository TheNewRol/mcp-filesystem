from __future__ import annotations
from core.config import Settings
from features.read_raw.model import ReadRawRequest
from infrastructure.fs.reader import read_raw


def execute(settings: Settings, req: ReadRawRequest) -> dict:
    return read_raw(settings.workspace_root, req.path, req.offset, req.length,
                    req.compute_sha256, settings.read_max_bytes)
