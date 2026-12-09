"""Request and response models for code generation."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class GenerateCodeRequest:
    """Request to generate code for a class, function, or module."""

    framework: str
    language: str | None
    code_type: str
    name: str
    description: str
    properties: dict


@dataclass
class GenerateCodeResponse:
    """Response with generated code."""

    framework: str
    language: str
    code_type: str
    code: str
    validation_passed: bool
    validation_errors: str | None
