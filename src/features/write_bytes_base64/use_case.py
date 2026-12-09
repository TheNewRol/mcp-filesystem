from __future__ import annotations
from core.config import Settings
from features.write_bytes_base64.model import WriteBytesB64Request
from infrastructure.fs.writer import write_bytes_b64


def execute(settings: Settings, req: WriteBytesB64Request) -> dict:
    return write_bytes_b64(
        settings.workspace_root, req.path, req.data_base64, req.expected_sha256,
        req.create, settings.write_max_bytes,
        settings.write_allowlist, settings.create_allowlist,
    )
