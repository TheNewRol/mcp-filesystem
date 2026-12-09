from __future__ import annotations
from core.config import Settings
from features.find_files.model import FindRequest
from infrastructure.fs.lister import find


def execute(settings: Settings, req: FindRequest) -> dict:
    return find(settings.workspace_root, req.paths, req.glob, req.max_hits)
