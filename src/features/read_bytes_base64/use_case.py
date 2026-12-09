from __future__ import annotations
from core.config import Settings
from features.read_bytes_base64.model import ReadBytesB64Request
from infrastructure.fs.reader import read_bytes_b64


def execute(settings: Settings, req: ReadBytesB64Request) -> dict:
    return read_bytes_b64(settings.workspace_root, req.path, req.offset, req.length,
                          req.compute_sha256, settings.read_max_bytes)
