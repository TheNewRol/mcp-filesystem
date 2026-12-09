from __future__ import annotations

from dataclasses import asdict

from core.config import Settings
from features.extract_docstrings.model import ExtractDocstringsRequest
from infrastructure.extractors.client import DocumentationClient
from shared.denylist import is_denied
from shared.paths import resolve_in_workspace


def execute(settings: Settings, req: ExtractDocstringsRequest,
            client: DocumentationClient | None = None) -> dict:
    client = client or DocumentationClient()
    all_symbols: list[dict] = []
    for rel in req.paths:
        if is_denied(rel):
            continue
        base = resolve_in_workspace(settings.workspace_root, rel)
        if not base.exists() or not base.is_dir():
            continue
        result = client.extract_all(base, language=req.language)
        all_symbols.extend([asdict(s) for s in result.symbols])
    return {"symbols": all_symbols, "count": len(all_symbols), "language": req.language}
