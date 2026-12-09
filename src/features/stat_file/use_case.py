from __future__ import annotations
from core.config import Settings
from features.stat_file.model import StatRequest
from infrastructure.fs.reader import stat_file


def execute(settings: Settings, req: StatRequest) -> dict:
    return stat_file(settings.workspace_root, req.path)
