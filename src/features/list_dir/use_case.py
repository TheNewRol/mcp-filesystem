from __future__ import annotations
from core.config import Settings
from features.list_dir.model import ListDirRequest
from infrastructure.fs.lister import list_dir


def execute(settings: Settings, req: ListDirRequest) -> dict:
    max_entries = int(req.max_entries or settings.list_max_entries)
    return list_dir(settings.workspace_root, req.path, req.recursive, req.glob, max_entries)
