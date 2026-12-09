from __future__ import annotations

from dataclasses import asdict

from core.config import Settings
from features.extract_sql_schema.model import ExtractSqlSchemaRequest
from infrastructure.extractors.client import DocumentationClient
from infrastructure.extractors.sql_schema import to_mermaid_er
from shared.denylist import is_denied
from shared.paths import resolve_in_workspace


def execute(settings: Settings, req: ExtractSqlSchemaRequest,
            client: DocumentationClient | None = None) -> dict:
    client = client or DocumentationClient()
    all_tables = []
    for rel in req.paths:
        if is_denied(rel):
            continue
        base = resolve_in_workspace(settings.workspace_root, rel)
        if not base.exists() or not base.is_dir():
            continue
        result = client.extract_all(base)
        all_tables.extend(result.tables)

    payload = {
        "tables": [asdict(t) for t in all_tables],
        "count": len(all_tables),
    }
    if req.include_mermaid:
        payload["mermaid_er"] = to_mermaid_er(all_tables) if all_tables else "erDiagram\n"
    return payload
