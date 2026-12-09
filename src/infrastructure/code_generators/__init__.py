"""Code generation infrastructure for multiple frameworks and languages."""
from __future__ import annotations

from .base import CodeGenerationRequest, CodeGeneratorStrategy
from .factory import CodeGeneratorFactory
from .wordpress_php_generator import WordPressPHPGenerator
from .nestjs_typescript_generator import NestJSTypeScriptGenerator
from .express_typescript_generator import ExpressTypeScriptGenerator

__all__ = [
    "CodeGenerationRequest",
    "CodeGeneratorStrategy",
    "CodeGeneratorFactory",
    "WordPressPHPGenerator",
    "NestJSTypeScriptGenerator",
    "ExpressTypeScriptGenerator",
]
