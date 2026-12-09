from __future__ import annotations
from core.config import Settings
from features.apply_patch.model import ApplyPatchRequest
from infrastructure.fs.patcher import apply_patch


def execute(settings: Settings, req: ApplyPatchRequest) -> dict:
    return apply_patch(
        settings.workspace_root, req.path, req.unified_diff, req.expected_sha256,
        req.create_if_missing, req.dry_run,
        settings.write_allowlist, settings.create_allowlist,
    )
