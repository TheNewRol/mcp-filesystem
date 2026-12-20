"""files_read_image: returns MCP image content instead of the JSON envelope.

On success: [Image, short JSON text with sizes]. On error the tool raises
ToolError("<CODE>: <message>") so the client gets isError=true, which is how
MCP reports a failed tool call whose success result is not JSON.
"""
from __future__ import annotations

import json

from mcp.server.fastmcp.exceptions import ToolError
from mcp.server.fastmcp.utilities.types import Image

from core.config import Settings
from core.response import from_exception
from features.read_image.model import ReadImageRequest
from features.read_image.use_case import execute


def handle(settings: Settings, path: str, max_dimension: int) -> list:
    try:
        img = execute(settings, ReadImageRequest(path=path, max_dimension=max_dimension))
    except Exception as exc:
        error = from_exception(exc)["error"]
        raise ToolError(f"{error['code']}: {error['message']}") from exc
    meta = {
        "path": path,
        "format": img.format,
        "width": img.width,
        "height": img.height,
        "original_width": img.original_width,
        "original_height": img.original_height,
        "original_size": img.original_size,
        "returned_size": len(img.data),
        "resized": img.resized,
    }
    return [Image(data=img.data, format=img.format), json.dumps(meta)]

