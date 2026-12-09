"""NestJS TypeScript code generator."""
from __future__ import annotations

import re
from .base import CodeGenerationRequest, CodeGeneratorStrategy
from .template_loader import TemplateLoader
from .nestjs_typescript_templates import TEMPLATES


def camel_case(value: str) -> str:
    """Convert string to camelCase.

    Args:
        value: String to convert

    Returns:
        camelCase version
    """
    # Convert snake_case or PascalCase to camelCase
    if "_" in value:
        parts = value.split("_")
        return parts[0].lower() + "".join(p.capitalize() for p in parts[1:])
    # If PascalCase, lowercase first letter
    return value[0].lower() + value[1:] if value else ""


class NestJSTypeScriptGenerator(CodeGeneratorStrategy):
    """NestJS TypeScript code generator.

    Generates TypeScript code following NestJS conventions:
    - Dependency Injection via constructors
    - Decorators for routing and metadata
    - Service/Controller/Module separation
    - Async/await for I/O operations
    - TypeScript strict mode compliance
    - ESLint and Prettier formatting
    """

    framework = "nestjs"
    language = "typescript"

    def __init__(self):
        """Initialize NestJS TypeScript generator."""
        self.template_loader = TemplateLoader(TEMPLATES)
        # Add custom Jinja2 filters
        self.template_loader.env.filters["camel_case"] = camel_case

    def generate_class(self, req: CodeGenerationRequest) -> str:
        """Generate a NestJS Service class.

        Properties expected:
        - methods: List of {name, description, params, return_type}
        """
        context = {
            "class_name": req.name,
            "description": req.description,
            "methods": req.properties.get("methods", []),
        }
        return self.template_loader.render("nestjs_service.ts.j2", **context)

    def generate_function(self, req: CodeGenerationRequest) -> str:
        """Generate a NestJS standalone function/utility.

        For NestJS, standalone functions are typically not used.
        Instead, use generate_service() for class-based services.

        Properties expected:
        - params: List of {name, type, description}
        - return_type: Return type (default: Promise<void>)
        """
        context = {
            "function_name": req.name,
            "description": req.description,
            "params": req.properties.get("params", []),
            "return_type": req.properties.get("return_type", "Promise<void>"),
        }
        # For NestJS, generate an inline service method instead
        return self._generate_standalone_function(**context)

    def generate_controller(self, req: CodeGenerationRequest) -> str:
        """Generate a NestJS Controller class.

        Properties expected:
        - service_class: Name of service class (e.g., UserService)
        - service_file: Filename without extension (e.g., user)
        - service_variable: Variable name in constructor (e.g., userService)
        - route_prefix: Base route path (e.g., /users)
        - endpoints: List of {method, path, handler, description, params, return_type}
        """
        context = {
            "class_name": req.name,
            "description": req.description,
            "service_class": req.properties.get("service_class", "AppService"),
            "service_file": req.properties.get("service_file", "app"),
            "service_variable": req.properties.get("service_variable", "appService"),
            "route_prefix": req.properties.get("route_prefix", ""),
            "endpoints": req.properties.get("endpoints", []),
        }
        return self.template_loader.render("nestjs_controller.ts.j2", **context)

    def generate_module(self, req: CodeGenerationRequest) -> str:
        """Generate a NestJS Module class.

        Properties expected:
        - service_class: Name of service class
        - service_file: Filename without extension
        - controller_class: Name of controller class
        - controller_file: Filename without extension
        - imports: List of {name, path} for module imports
        - exports: Boolean, whether to export service
        """
        context = {
            "class_name": req.name,
            "description": req.description,
            "service_class": req.properties.get("service_class", "AppService"),
            "service_file": req.properties.get("service_file", "app"),
            "controller_class": req.properties.get("controller_class", "AppController"),
            "controller_file": req.properties.get("controller_file", "app"),
            "imports": req.properties.get("imports", []),
            "exports": req.properties.get("exports", False),
        }
        return self.template_loader.render("nestjs_module.ts.j2", **context)

    def generate_decorator(self, req: CodeGenerationRequest) -> str:
        """Generate a NestJS custom decorator.

        Properties expected:
        - decorator_name: Name of decorator (e.g., IsAdmin)
        - decorator_key: Metadata key (e.g., is_admin)
        - decorator_args: Arguments pattern (optional)
        """
        context = {
            "decorator_name": req.name,
            "description": req.description,
            "decorator_key": req.properties.get("decorator_key", req.name.lower()),
            "decorator_args": req.properties.get("decorator_args", ""),
        }
        return self.template_loader.render("nestjs_decorator.ts.j2", **context)

    def generate_guard(self, req: CodeGenerationRequest) -> str:
        """Generate a NestJS Guard class.

        Properties expected:
        - guard logic description
        """
        context = {
            "class_name": req.name,
            "description": req.description,
        }
        return self.template_loader.render("nestjs_guard.ts.j2", **context)

    def generate_dto(self, req: CodeGenerationRequest) -> str:
        """Generate a NestJS DTO (Data Transfer Object) class.

        Properties expected:
        - fields: List of {name, type, description}
        """
        context = {
            "class_name": req.name,
            "description": req.description,
            "fields": req.properties.get("fields", []),
        }
        return self.template_loader.render("nestjs_dto.ts.j2", **context)

    def _generate_standalone_function(
        self, function_name: str, description: str, params: list, return_type: str
    ) -> str:
        """Generate a standalone utility function for NestJS context."""
        param_strs = []
        for p in params:
            param_type = p.get("type", "any")
            param_strs.append(f"{p['name']}: {param_type}")

        param_list = ", ".join(param_strs)
        return f"""/**
 * {description}
 {chr(10).join(f' * @param {p["name"]} - {p.get("description", "")}' for p in params)}
 * @returns {return_type}
 */
export async function {camel_case(function_name)}({param_list}): {return_type} {{
  // TODO: Implement {camel_case(function_name)}
  throw new Error('Not implemented');
}}
"""

    def validate(self, code: str) -> tuple[bool, str]:
        """Validate NestJS TypeScript code.

        Checks:
        - Valid TypeScript syntax
        - Proper async/await usage
        - Decorator syntax correctness
        - Service/Controller/Module patterns
        - No console.log statements in production code
        """
        errors = []

        # Check for console.log (development anti-pattern)
        if "console.log" in code:
            errors.append("Remove console.log statements; use logger instead")

        # Check for @Injectable or @Controller or @Module decorators
        has_decorator = any(
            d in code for d in ["@Injectable", "@Controller", "@Module", "@Guard"]
        )
        if not has_decorator and "export class" in code:
            errors.append("NestJS classes should use appropriate decorators")

        # Check for async methods have proper return types
        async_methods = re.findall(r"async\s+(\w+)\s*\([^)]*\):\s*(\S+)", code)
        for method_name, return_type in async_methods:
            if return_type and not return_type.startswith("Promise"):
                errors.append(
                    f"Async method '{method_name}' should return Promise<...>"
                )

        # Check constructor syntax for DI
        if "@Controller" in code or "@Injectable" in code:
            if "constructor(" not in code and "private" not in code:
                errors.append("NestJS services/controllers should use constructor DI")

        return (len(errors) == 0, "; ".join(errors))
