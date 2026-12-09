from __future__ import annotations
from core.config import Settings
from features.search_workspace.model import SearchWorkspaceRequest
from infrastructure.search.base import SearchRequest
from infrastructure.search.client import SearchClient


def execute(settings: Settings, req: SearchWorkspaceRequest,
            client: SearchClient | None = None) -> dict:
    # Sin `globs` explicitos se busca en TODOS los archivos (respetando el
    # denylist), no en una lista blanca de extensiones. Restringir por defecto
    # provocaba 0 hits sobre .php/.ts/etc. y se confundia con un "indice stale".
    client = client or SearchClient()
    sr = SearchRequest(
        workspace_root=settings.workspace_root,
        paths=req.paths,
        pattern=req.pattern,
        is_regex=req.is_regex,
        case_mode=req.case_mode,
        globs=req.globs,
        max_hits=int(req.max_hits or settings.search_max_hits),
        max_file_bytes=settings.search_max_file_bytes,
        rg_timeout_s=settings.rg_timeout_s,
    )
    return client.search(sr)
