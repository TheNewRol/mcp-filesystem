"""Base class and contracts for code generators."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class CodeGenerationRequest:
    """Generic code generation request."""

    name: str
    description: str
    properties: dict


class CodeGeneratorStrategy(ABC):
    """Abstract base class for code generators.

    Implements Strategy pattern to support multiple frameworks and languages.
    """

    framework: str = ""
    language: str = ""

    @abstractmethod
    def generate_class(self, req: CodeGenerationRequest) -> str:
        """Generate a class/struct/interface.

        Args:
            req: Generation request with name, description, properties

        Returns:
            Generated code as string
        """
        pass

    @abstractmethod
    def generate_function(self, req: CodeGenerationRequest) -> str:
        """Generate a function/method.

        Args:
            req: Generation request

        Returns:
            Generated code as string
        """
        pass

    @abstractmethod
    def validate(self, code: str) -> tuple[bool, str]:
        """Validate generated code against framework standards.

        Args:
            code: Generated code to validate

        Returns:
            Tuple of (is_valid, error_message)
        """
        pass
