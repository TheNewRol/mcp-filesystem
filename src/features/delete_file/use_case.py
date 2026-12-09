from __future__ import annotations
from core.config import Settings
from features.delete_file.model import DeleteFileRequest
from infrastructure.fs.writer import delete_file


def execute(settings: Settings, req: DeleteFileRequest) -> dict:
    return delete_file(settings.workspace_root, req.path, req.expected_sha256,
                       req.missing_ok, settings.write_allowlist)
