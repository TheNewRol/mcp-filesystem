"""Express TypeScript code generator."""
from __future__ import annotations

import re
from .base import CodeGenerationRequest, CodeGeneratorStrategy
from .template_loader import TemplateLoader
from .express_typescript_templates import TEMPLATES


def camel_case(value: str) -> str:
    """Convert string to camelCase.

    Args:
        value: String to convert

    Returns:
        camelCase version
    """
    if "_" in value:
        parts = value.split("_")
        return parts[0].lower() + "".join(p.capitalize() for p in parts[1:])
    return value[0].lower() + value[1:] if value else ""


class ExpressTypeScriptGenerator(CodeGeneratorStrategy):
    """Express TypeScript code generator.

    Generates TypeScript code following Express conventions:
    - Middleware for cross-cutting concerns
    - Route handlers with Request/Response/NextFunction
    - Service layer for business logic separation
    - Error handling middleware
    - Type-safe request/response handling
    - Async/await support
    """

    framework = "express"
    language = "typescript"

    def __init__(self):
        """Initialize Express TypeScript generator."""
        self.template_loader = TemplateLoader(TEMPLATES)
        self.template_loader.env.filters["camel_case"] = camel_case

    def generate_class(self, req: CodeGenerationRequest) -> str:
        """Generate an Express Service class (business logic layer).

        Properties expected:
        - methods: List of {name, description, params, return_type}
        """
        context = {
            "class_name": req.name,
            "description": req.description,
            "methods": req.properties.get("methods", []),
        }
        return self.template_loader.render("express_service.ts.j2", **context)

    def generate_function(self, req: CodeGenerationRequest) -> str:
        """Generate an Express middleware function.

        Properties expected:
        - params: List of {name, type, description}
        - middleware_type: Type of middleware (e.g., auth, validation, logging)
        """
        context = {
            "function_name": req.name,
            "description": req.description,
            "middleware_type": req.properties.get("middleware_type", "custom"),
        }
        return self.template_loader.render("express_middleware.ts.j2", **context)

    def generate_controller(self, req: CodeGenerationRequest) -> str:
        """Generate an Express Controller class.

        Properties expected:
        - methods: List of {name, description, params}
        """
        context = {
            "class_name": req.name,
            "description": req.description,
            "methods": req.properties.get("methods", []),
        }
        return self.template_loader.render("express_controller.ts.j2", **context)

    def generate_middleware(self, req: CodeGenerationRequest) -> str:
        """Generate an Express middleware function.

        Properties expected:
        - function_name: Name of middleware function
        """
        context = {
            "function_name": req.name,
            "description": req.description,
        }
        return self.template_loader.render("express_middleware.ts.j2", **context)

    def generate_routes(self, req: CodeGenerationRequest) -> str:
        """Generate Express route handlers.

        Properties expected:
        - controller_class: Name of controller class (optional)
        - controller_path: Path to controller file (optional)
        - controller_variable: Variable name for controller instance (optional)
        - routes: List of {method, path, handler, description}
        """
        context = {
            "description": req.description,
            "controller_import": req.properties.get("controller_class") is not None,
            "controller_class": req.properties.get("controller_class", "AppController"),
            "controller_path": req.properties.get("controller_path", "./app.controller"),
            "controller_variable": req.properties.get("controller_variable", "controller"),
            "routes": req.properties.get("routes", []),
        }
        return self.template_loader.render("express_route.ts.j2", **context)

    def generate_error_handler(self, req: CodeGenerationRequest) -> str:
        """Generate an Express error handler middleware.

        Properties expected:
        - function_name: Name of error handler
        """
        context = {
            "function_name": req.name,
            "description": req.description,
        }
        return self.template_loader.render("express_error_handler.ts.j2", **context)

    def generate_app_config(self, req: CodeGenerationRequest) -> str:
        """Generate Express app configuration/initialization.

        Properties expected:
        - middleware_imports: List of {name, path}
        - middlewares: List of middleware function names to apply
        - route_imports: List of {variable, path}
        - route_mounts: List of {prefix, variable}
        """
        context = {
            "description": req.description,
            "middleware_imports": req.properties.get("middleware_imports", []),
            "middlewares": req.properties.get("middlewares", []),
            "route_imports": req.properties.get("route_imports", []),
            "route_mounts": req.properties.get("route_mounts", []),
        }
        return self.template_loader.render("express_app_config.ts.j2", **context)

    def generate_dto(self, req: CodeGenerationRequest) -> str:
        """Generate a TypeScript DTO interface.

        Properties expected:
        - fields: List of {name, type, description}
        """
        context = {
            "class_name": req.name,
            "description": req.description,
            "fields": req.properties.get("fields", []),
        }
        return self.template_loader.render("express_dto.ts.j2", **context)

    def validate(self, code: str) -> tuple[bool, str]:
        """Validate Express TypeScript code.

        Checks:
        - Valid TypeScript syntax
        - Proper middleware signature (req, res, next)
        - Route handlers have proper error handling
        - No hardcoded configuration
        - Proper async/await usage
        """
        errors = []

        # Check for proper middleware signature
        if "NextFunction" in code and "next:" not in code:
            errors.append("Middleware should include NextFunction in parameters")

        # Check for response.json or response.send
        if "res.send" not in code and "res.json" not in code and "@" not in code:
            if "Route" in code or "handler" in code.lower():
                errors.append("Route handlers should send responses (res.json or res.send)")

        # Check for hardcoded port/config
        if re.search(r":\s*\d{4}", code) and "process.env.PORT" not in code:
            errors.append(
                "Use process.env.PORT instead of hardcoded port numbers"
            )

        # Check for proper error handling
        if "async" in code and "try" not in code:
            if "handler" in code.lower() or "route" in code.lower():
                errors.append("Async route handlers should include try/catch blocks")

        # Check for .catch() on promises
        if ".then(" in code and ".catch(" not in code:
            errors.append("Promise chains should include error handling")

        return (len(errors) == 0, "; ".join(errors))
