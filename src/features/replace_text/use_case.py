from __future__ import annotations
from core.config import Settings
from features.replace_text.model import ReplaceTextRequest
from infrastructure.fs.writer import replace_in_file


def execute(settings: Settings, req: ReplaceTextRequest) -> dict:
    return replace_in_file(
        settings.workspace_root, req.path, req.search, req.replace,
        req.expected_count, req.expected_sha256, req.encoding,
        settings.write_max_bytes, settings.write_allowlist,
    )
