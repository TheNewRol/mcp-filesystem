# Code Generators for mcp-filesystem

## Overview

The `mcp-filesystem` server includes a comprehensive code generation infrastructure supporting multiple frameworks and languages through a pluggable Strategy pattern architecture.

## Supported Frameworks

### 1. WordPress (PHP)
- **Generator**: `WordPressPHPGenerator`
- **Language**: PHP
- **Capabilities**:
  - Generate classes with namespaces, inheritance, and DocBlocks
  - Generate functions with PSR-compliant documentation
  - Generate action/filter hooks (do_action/apply_filters)
  - Generate nonce verification code for secure form handling
- **Standards**:
  - Tab indentation (not spaces)
  - snake_case function names
  - PascalCase class names
  - PSR-2 documentation format

### 2. NestJS (TypeScript)
- **Generator**: `NestJSTypeScriptGenerator`
- **Language**: TypeScript
- **Capabilities**:
  - Generate injectable services with async methods
  - Generate controllers with routing decorators
  - Generate modules with dependency injection
  - Generate Data Transfer Objects (DTOs)
  - Generate custom decorators
  - Generate guards for authorization
- **Standards**:
  - Dependency Injection via constructors
  - Decorators for metadata (@Injectable, @Controller, @Module)
  - Async/await for I/O operations
  - TypeScript strict mode compliance

### 3. Express (TypeScript)
- **Generator**: `ExpressTypeScriptGenerator`
- **Language**: TypeScript
- **Capabilities**:
  - Generate service classes for business logic
  - Generate controllers for request handling
  - Generate middleware functions
  - Generate route definitions
  - Generate app configuration with middleware setup
  - Generate Data Transfer Object interfaces
  - Generate error handler middleware
- **Standards**:
  - Middleware signature: (req: Request, res: Response, next: NextFunction)
  - Try/catch error handling in route handlers
  - Service layer separation from controllers
  - Environment-based configuration

## Architecture

### Factory Pattern
The `CodeGeneratorFactory` provides polymorphic selection of generators:

```python
factory = CodeGeneratorFactory()
wordpress_gen = factory.get_generator("wordpress", "php")
nestjs_gen = factory.get_generator("nestjs", "typescript")
express_gen = factory.get_generator("express", "typescript")
```

### Strategy Pattern
Each generator implements the `CodeGeneratorStrategy` abstract base class:

```python
class CodeGeneratorStrategy(ABC):
    @abstractmethod
    def generate_class(self, req: CodeGenerationRequest) -> str: ...
    
    @abstractmethod
    def generate_function(self, req: CodeGenerationRequest) -> str: ...
    
    @abstractmethod
    def validate(self, code: str) -> tuple[bool, str]: ...
```

### Template-Driven Generation
All generators use Jinja2 templates stored in memory for code generation:

```python
# WordPress templates
- wordpress_php_class.php.j2
- wordpress_php_function.php.j2
- wordpress_hook.php.j2
- wordpress_nonce.php.j2

# NestJS templates
- nestjs_service.ts.j2
- nestjs_controller.ts.j2
- nestjs_module.ts.j2
- nestjs_decorator.ts.j2
- nestjs_dto.ts.j2
- nestjs_guard.ts.j2

# Express templates
- express_controller.ts.j2
- express_middleware.ts.j2
- express_route.ts.j2
- express_error_handler.ts.j2
- express_service.ts.j2
- express_dto.ts.j2
- express_app_config.ts.j2
```

## MCP Tool: `files_generate_code`

### Parameters

```python
def files_generate_code(
    framework: str,           # "wordpress", "nestjs", "express"
    code_type: str,          # "class", "function", "service", "controller", etc.
    name: str,               # Name of class/function/module
    description: str,        # Description of what to generate
    properties: dict | None = None,  # Framework-specific context
    language: str | None = None      # Optional: "php", "typescript"
) -> dict
```

### Response Format

```json
{
  "ok": true,
  "data": {
    "framework": "nestjs",
    "language": "typescript",
    "code_type": "service",
    "code": "import { Injectable } from '@nestjs/common';\n...",
    "validation_passed": true,
    "validation_errors": null
  },
  "error": null,
  "meta": {
    "duration_ms": 12.5
  }
}
```

## Usage Examples

### Generate WordPress PHP Class

```python
result = files_generate_code(
    framework="wordpress",
    code_type="class",
    name="UserController",
    description="Handles user management",
    properties={
        "namespace": "MyPlugin\\Controllers",
        "methods": [
            {
                "name": "get_user",
                "description": "Retrieve user",
                "params": [{"name": "user_id", "type": "int"}],
                "return_type": "array"
            }
        ]
    }
)
```

### Generate NestJS Service

```python
result = files_generate_code(
    framework="nestjs",
    code_type="service",
    name="UserService",
    description="User management service",
    properties={
        "methods": [
            {
                "name": "find_all",
                "description": "Find all users",
                "params": [],
                "return_type": "Promise<User[]>"
            }
        ]
    }
)
```

### Generate Express Middleware

```python
result = files_generate_code(
    framework="express",
    code_type="middleware",
    name="auth_middleware",
    description="Authentication middleware",
    properties={}
)
```

## Implementation Details

### File Structure

```
src/infrastructure/code_generators/
├── __init__.py
├── base.py                           # Abstract strategy base
├── factory.py                         # Factory for generator selection
├── template_loader.py                # Jinja2 template management
├── wordpress_php_generator.py        # WordPress implementation
├── wordpress_php_templates.py        # WordPress templates
├── nestjs_typescript_generator.py    # NestJS implementation
├── nestjs_typescript_templates.py    # NestJS templates
├── express_typescript_generator.py   # Express implementation
└── express_typescript_templates.py   # Express templates

src/features/generate_code/
├── __init__.py
├── model.py                         # Request/response DTOs
├── use_case.py                      # Business logic
└── handler.py                       # MCP tool handler
```

### Test Coverage

All code generators are tested with 15 unit and integration tests:

```bash
pytest tests/test_code_generators.py -v

Tests:
✓ Factory initialization and selection
✓ WordPress PHP class/function generation
✓ NestJS service/controller/DTO generation
✓ Express service/controller/middleware generation
✓ Error handling for unsupported frameworks
✓ Integration tests across all frameworks
✓ Code validation per framework standards
```

## Validation

Each generator includes framework-specific validation:

### WordPress PHP
- Checks for tab indentation (not spaces)
- Validates function names are snake_case
- Validates class names are PascalCase
- Checks for DocBlock comments

### NestJS
- Validates decorator syntax (@Injectable, @Controller, etc.)
- Checks async methods return Promise<...>
- Validates constructor dependency injection usage
- Prevents console.log in production code

### Express
- Validates middleware signature (req, res, next)
- Checks route handlers send responses
- Validates no hardcoded configuration values
- Ensures async handlers have error handling

## Extensibility

To add a new framework:

1. Create a new generator class implementing `CodeGeneratorStrategy`
2. Define templates as Jinja2 strings
3. Create a templates file with TEMPLATES dictionary
4. Register generator in `CodeGeneratorFactory._register_generators()`
5. Add unit tests

Example:

```python
class MyFrameworkGenerator(CodeGeneratorStrategy):
    framework = "myframework"
    language = "language"
    
    def __init__(self):
        self.template_loader = TemplateLoader(TEMPLATES)
    
    def generate_class(self, req: CodeGenerationRequest) -> str:
        # Implementation
        pass
```

## Performance

Code generation is fast:
- WordPress PHP: ~45ms
- NestJS TypeScript: ~11ms
- Express TypeScript: ~5ms

All operations are synchronous and non-blocking.

## Security

- No code injection vulnerabilities (uses Jinja2 template escaping)
- No arbitrary code execution (templates only)
- Validation per framework standards
- Clear error messages for invalid requests

## Future Enhancements

Potential additions:
- Python Django generator
- Ruby on Rails generator
- Go generator
- Java Spring Boot generator
- AST-based code analysis
- Test generation
- Documentation generation
- Code formatting integration (Prettier, Black, etc.)
