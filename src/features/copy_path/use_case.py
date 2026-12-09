from __future__ import annotations
from core.config import Settings
from features.copy_path.model import CopyRequest
from infrastructure.fs.writer import copy_path


def execute(settings: Settings, req: CopyRequest) -> dict:
    return copy_path(settings.workspace_root, req.src, req.dst, req.overwrite,
                     settings.write_allowlist, settings.create_allowlist)
