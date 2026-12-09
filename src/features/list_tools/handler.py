"""MCP tool handler for listing all available tools."""
from __future__ import annotations

import json
from pathlib import Path

from core.config import Settings
from core.response import Timed, ok, from_exception


def handle(settings: Settings, filter: str | None = None) -> dict:
    """List all available MCP tools with complete schemas.

    Args:
        settings: Application settings
        filter: Optional filter by category or tool name pattern
               (e.g., 'read', 'write', 'generate', 'search')

    Returns:
        Standard MCP envelope with tools list and metadata
    """
    try:
        with Timed() as t:
            # Load schema from tools.schema.json
            schema_path = Path(__file__).parent.parent.parent.parent / "tools.schema.json"
            with open(schema_path, "r") as f:
                schema = json.load(f)

            tools = schema.get("tools", [])
            categories = schema.get("categories", {})
            error_codes = schema.get("error_codes", {})

            # Filter if requested
            if filter:
                filter_lower = filter.lower()
                # Check if it's a category
                if filter_lower in categories:
                    tool_names = categories[filter_lower]
                    tools = [t for t in tools if t["name"] in tool_names]
                else:
                    # Filter by name pattern
                    tools = [t for t in tools if filter_lower in t["name"].lower()]

            response_data = {
                "tools": tools,
                "count": len(tools),
                "categories": categories,
                "error_codes": error_codes,
                "version": schema.get("version"),
                "server": schema.get("server"),
            }

            return ok(response_data, meta=t.meta())
    except Exception as exc:
        return from_exception(exc)
