from __future__ import annotations
from core.config import Settings
from features.move_path.model import MoveRequest
from infrastructure.fs.writer import move_path


def execute(settings: Settings, req: MoveRequest) -> dict:
    return move_path(settings.workspace_root, req.src, req.dst, req.overwrite,
                     settings.write_allowlist, settings.create_allowlist)
