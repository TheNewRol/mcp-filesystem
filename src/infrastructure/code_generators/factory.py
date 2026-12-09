"""Factory for selecting code generators by framework."""
from __future__ import annotations

from .base import CodeGeneratorStrategy
from .wordpress_php_generator import WordPressPHPGenerator
from .nestjs_typescript_generator import NestJSTypeScriptGenerator
from .express_typescript_generator import ExpressTypeScriptGenerator


class CodeGeneratorFactory:
    """Factory for selecting and managing code generators.

    Implements the Factory pattern to provide polymorphic selection of
    code generators based on framework and language.
    """

    def __init__(self):
        """Initialize factory with all available generators."""
        self._generators: dict[str, CodeGeneratorStrategy] = {}
        self._register_generators()

    def _register_generators(self) -> None:
        """Register all available code generators."""
        # WordPress PHP
        wordpress_gen = WordPressPHPGenerator()
        key = f"{wordpress_gen.framework}:{wordpress_gen.language}"
        self._generators[key] = wordpress_gen

        # NestJS TypeScript
        nestjs_gen = NestJSTypeScriptGenerator()
        key = f"{nestjs_gen.framework}:{nestjs_gen.language}"
        self._generators[key] = nestjs_gen

        # Express TypeScript
        express_gen = ExpressTypeScriptGenerator()
        key = f"{express_gen.framework}:{express_gen.language}"
        self._generators[key] = express_gen

    def get_generator(
        self, framework: str, language: str | None = None
    ) -> CodeGeneratorStrategy:
        """Get a code generator for a specific framework.

        Args:
            framework: Framework name (e.g., 'wordpress', 'nestjs', 'express')
            language: Optional language specification (e.g., 'php', 'typescript')

        Returns:
            CodeGeneratorStrategy instance for the framework

        Raises:
            ValueError: If framework is not supported
        """
        # Try exact match first
        if language:
            key = f"{framework}:{language}"
            if key in self._generators:
                return self._generators[key]

        # Try framework-only match
        for key, gen in self._generators.items():
            if key.startswith(f"{framework}:"):
                return gen

        # Not found
        supported = ", ".join(self._generators.keys())
        raise ValueError(
            f"Unsupported framework: '{framework}'. "
            f"Supported frameworks: {supported}"
        )

    def list_generators(self) -> list[dict[str, str]]:
        """List all available code generators.

        Returns:
            List of dicts with 'framework' and 'language' keys
        """
        result = []
        for key, gen in self._generators.items():
            framework, language = key.split(":")
            result.append(
                {
                    "framework": framework,
                    "language": language,
                    "description": gen.__class__.__doc__ or "No description",
                }
            )
        return sorted(result, key=lambda x: x["framework"])
