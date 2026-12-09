from __future__ import annotations
from core.config import Settings
from features.write_text.model import WriteTextRequest
from infrastructure.fs.writer import write_text


def execute(settings: Settings, req: WriteTextRequest) -> dict:
    return write_text(
        settings.workspace_root, req.path, req.text, req.expected_sha256,
        req.create, req.encoding, settings.write_max_bytes,
        settings.write_allowlist, settings.create_allowlist,
    )
