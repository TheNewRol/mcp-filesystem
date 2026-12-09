"""WordPress PHP code generator."""
from __future__ import annotations

import re
from .base import CodeGenerationRequest, CodeGeneratorStrategy
from .template_loader import TemplateLoader
from .wordpress_php_templates import TEMPLATES


def snake_case(value: str) -> str:
    """Convert string to snake_case.

    Args:
        value: String to convert

    Returns:
        snake_case version
    """
    s1 = re.sub("(.)([A-Z][a-z]+)", r"\1_\2", value)
    return re.sub("([a-z0-9])([A-Z])", r"\1_\2", s1).lower()


class WordPressPHPGenerator(CodeGeneratorStrategy):
    """WordPress PHP code generator.

    Generates PHP code following WordPress coding standards:
    - Tabs for indentation
    - snake_case for functions
    - PascalCase for classes
    - Proper sanitization/escaping
    - DocBlock comments
    """

    framework = "wordpress"
    language = "php"

    def __init__(self):
        """Initialize WordPress PHP generator."""
        self.template_loader = TemplateLoader(TEMPLATES)
        # Add custom Jinja2 filter
        self.template_loader.env.filters["snake_case"] = snake_case

    def generate_class(self, req: CodeGenerationRequest) -> str:
        """Generate a WordPress PHP class.

        Properties expected:
        - namespace (optional): PHP namespace
        - methods: List of {name, description, params, return_type, static}
        - extends (optional): Parent class
        - package (default: "MyPlugin")
        - version (default: "1.0.0")
        """
        context = {
            "class_name": req.name,
            "description": req.description,
            "namespace": req.properties.get("namespace"),
            "methods": req.properties.get("methods", []),
            "extends": req.properties.get("extends"),
            "package": req.properties.get("package", "MyPlugin"),
            "version": req.properties.get("version", "1.0.0"),
        }
        return self.template_loader.render("wordpress_php_class.php.j2", **context)

    def generate_function(self, req: CodeGenerationRequest) -> str:
        """Generate a WordPress PHP function.

        Properties expected:
        - params: List of {name, type, description}
        - return_type: Return type
        - long_description (optional): Longer description
        - package (default: "MyPlugin")
        - version (default: "1.0.0")
        """
        context = {
            "function_name": req.name,
            "description": req.description,
            "params": req.properties.get("params", []),
            "return_type": req.properties.get("return_type", "void"),
            "long_description": req.properties.get("long_description"),
            "package": req.properties.get("package", "MyPlugin"),
            "version": req.properties.get("version", "1.0.0"),
        }
        return self.template_loader.render("wordpress_php_function.php.j2", **context)

    def generate_hook(self, req: CodeGenerationRequest) -> str:
        """Generate a WordPress hook (action or filter).

        Properties expected:
        - hook_name: Name of hook (without 'wp_' prefix usually)
        - hook_type: "action" or "filter"
        - params: List of {name, type, description}
        - return_type (for filters): Return type
        - package (default: "MyPlugin")
        - version (default: "1.0.0")
        """
        context = {
            "description": req.description,
            "hook_name": req.name,
            "hook_type": req.properties.get("hook_type", "action"),
            "params": req.properties.get("params", []),
            "return_type": req.properties.get("return_type"),
            "package": req.properties.get("package", "MyPlugin"),
            "version": req.properties.get("version", "1.0.0"),
        }
        return self.template_loader.render("wordpress_hook.php.j2", **context)

    def generate_nonce_form(self, req: CodeGenerationRequest) -> str:
        """Generate WordPress nonce verification code.

        Properties expected:
        - nonce_field: POST field name holding nonce
        - nonce_action: Action name for nonce
        - fields: List of {name, key, type}
        - package (default: "MyPlugin")
        - version (default: "1.0.0")
        """
        context = {
            "description": req.description,
            "nonce_field": req.properties.get("nonce_field", "_nonce"),
            "nonce_action": req.properties.get("nonce_action", "form_action"),
            "fields": req.properties.get("fields", []),
            "package": req.properties.get("package", "MyPlugin"),
            "version": req.properties.get("version", "1.0.0"),
        }
        return self.template_loader.render("wordpress_nonce.php.j2", **context)

    def validate(self, code: str) -> tuple[bool, str]:
        """Validate WordPress PHP code.

        Checks:
        - Proper indentation (tabs not spaces)
        - Function names are snake_case
        - Class names are PascalCase
        - Proper DocBlock format
        """
        errors = []

        # Check for spaces at start of line (should be tabs)
        lines = code.split("\n")
        for i, line in enumerate(lines, 1):
            if line and line[0] == " " and not line.startswith("\t"):
                errors.append(f"Line {i}: Use tabs for indentation, not spaces")

        # Check function names are snake_case
        func_matches = re.findall(r"function\s+(\w+)\s*\(", code)
        for func_name in func_matches:
            if func_name != snake_case(func_name):
                errors.append(f"Function '{func_name}' should be snake_case")

        # Check class names are PascalCase
        class_matches = re.findall(r"class\s+(\w+)", code)
        for class_name in class_matches:
            if not class_name[0].isupper():
                errors.append(f"Class '{class_name}' should start with uppercase")

        # Check for DocBlock before functions
        if "/**" not in code or "@param" not in code:
            errors.append("Missing DocBlock comments")

        return (len(errors) == 0, "; ".join(errors))
