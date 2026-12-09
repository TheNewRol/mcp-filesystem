from __future__ import annotations
from core.config import Settings
from features.delete_dir.model import DeleteDirRequest
from infrastructure.fs.writer import delete_dir


def execute(settings: Settings, req: DeleteDirRequest) -> dict:
    return delete_dir(settings.workspace_root, req.path, req.recursive,
                      req.missing_ok, settings.write_allowlist)
