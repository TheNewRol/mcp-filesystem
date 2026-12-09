"""MCP tool handler for code generation."""
from __future__ import annotations

from dataclasses import asdict

from core.config import Settings
from core.response import Timed, ok, from_exception
from .use_case import execute
from .model import GenerateCodeRequest


def handle(
    settings: Settings,
    framework: str,
    code_type: str,
    name: str,
    description: str,
    properties: dict | None = None,
    language: str | None = None,
) -> dict:
    """Handle code generation request.

    Args:
        settings: Application settings
        framework: Framework name (wordpress, nestjs, express)
        code_type: Type of code to generate (class, function, controller, etc.)
        name: Name of the class/function/module
        description: Description of what to generate
        properties: Additional properties for code generation context
        language: Optional language specification (php, typescript)

    Returns:
        Standard MCP envelope with generated code
    """
    try:
        with Timed() as t:
            req = GenerateCodeRequest(
                framework=framework,
                language=language,
                code_type=code_type,
                name=name,
                description=description,
                properties=properties or {},
            )
            resp = execute(settings, req)
        return ok(asdict(resp), meta=t.meta())
    except Exception as exc:
        return from_exception(exc)
