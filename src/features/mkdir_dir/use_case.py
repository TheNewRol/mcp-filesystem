from __future__ import annotations
from core.config import Settings
from features.mkdir_dir.model import MkdirRequest
from infrastructure.fs.writer import mkdir_dir


def execute(settings: Settings, req: MkdirRequest) -> dict:
    return mkdir_dir(settings.workspace_root, req.path, req.parents, req.exist_ok,
                     settings.create_allowlist)
