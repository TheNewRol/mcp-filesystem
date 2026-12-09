from __future__ import annotations
from core.config import Settings
from features.info.model import InfoResponse


def execute(settings: Settings) -> InfoResponse:
    return InfoResponse(
        workspace_root=str(settings.workspace_root),
        read_max_bytes=settings.read_max_bytes,
        search_max_hits=settings.search_max_hits,
        search_max_file_bytes=settings.search_max_file_bytes,
        write_max_bytes=settings.write_max_bytes,
        list_max_entries=settings.list_max_entries,
        rg_timeout_s=settings.rg_timeout_s,
        write_allowlist=list(settings.write_allowlist),
        create_allowlist=list(settings.create_allowlist),
    )
