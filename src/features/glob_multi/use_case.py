from __future__ import annotations
from core.config import Settings
from features.glob_multi.model import GlobMultiRequest
from infrastructure.fs.lister import glob_multi


def execute(settings: Settings, req: GlobMultiRequest) -> dict:
    return glob_multi(settings.workspace_root, req.paths, req.globs, req.max_hits)
