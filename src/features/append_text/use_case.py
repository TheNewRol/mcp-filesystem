from __future__ import annotations
from core.config import Settings
from features.append_text.model import AppendTextRequest
from infrastructure.fs.writer import append_text


def execute(settings: Settings, req: AppendTextRequest) -> dict:
    return append_text(
        settings.workspace_root, req.path, req.text, req.expected_sha256,
        req.create, req.encoding, settings.write_max_bytes,
        settings.write_allowlist, settings.create_allowlist,
    )
