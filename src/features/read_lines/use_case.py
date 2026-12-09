from __future__ import annotations
from core.config import Settings
from features.read_lines.model import ReadLinesRequest
from infrastructure.fs.reader import read_lines


def execute(settings: Settings, req: ReadLinesRequest) -> dict:
    return read_lines(settings.workspace_root, req.path, req.start_line,
                      req.line_count, req.include_line_numbers, req.compute_sha256,
                      settings.read_max_bytes)
