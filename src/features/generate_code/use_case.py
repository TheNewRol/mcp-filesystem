"""Code generation use case."""
from __future__ import annotations

from core.config import Settings
from core.errors import ErrorCode, FilesystemError
from infrastructure.code_generators import CodeGenerationRequest, CodeGeneratorFactory
from .model import GenerateCodeRequest, GenerateCodeResponse


def execute(settings: Settings, req: GenerateCodeRequest) -> GenerateCodeResponse:
    """Execute code generation request.

    Args:
        settings: Application settings
        req: Code generation request with framework, code_type, name, description

    Returns:
        GenerateCodeResponse with generated code and validation results

    Raises:
        FilesystemError: If framework is not supported
    """
    factory = CodeGeneratorFactory()
    try:
        generator = factory.get_generator(req.framework, req.language)
    except ValueError as e:
        raise FilesystemError(
            ErrorCode.UNSUPPORTED_LANGUAGE,
            f"Code generator not available: {str(e)}",
        )

    code_req = CodeGenerationRequest(
        name=req.name,
        description=req.description,
        properties=req.properties,
    )

    code_type = req.code_type.lower()

    if code_type == "class":
        generated_code = generator.generate_class(code_req)
    elif code_type == "function":
        generated_code = generator.generate_function(code_req)
    elif code_type == "service":
        generated_code = generator.generate_class(code_req)
    elif code_type == "controller":
        if hasattr(generator, "generate_controller"):
            generated_code = generator.generate_controller(code_req)
        else:
            generated_code = generator.generate_class(code_req)
    elif code_type == "module":
        if hasattr(generator, "generate_module"):
            generated_code = generator.generate_module(code_req)
        else:
            generated_code = generator.generate_class(code_req)
    elif code_type == "middleware":
        if hasattr(generator, "generate_middleware"):
            generated_code = generator.generate_middleware(code_req)
        else:
            generated_code = generator.generate_function(code_req)
    elif code_type == "routes":
        if hasattr(generator, "generate_routes"):
            generated_code = generator.generate_routes(code_req)
        else:
            raise FilesystemError(
                ErrorCode.UNSUPPORTED_LANGUAGE,
                f"Code type '{code_type}' not supported by {req.framework}",
            )
    elif code_type == "dto":
        if hasattr(generator, "generate_dto"):
            generated_code = generator.generate_dto(code_req)
        else:
            raise FilesystemError(
                ErrorCode.UNSUPPORTED_LANGUAGE,
                f"Code type '{code_type}' not supported by {req.framework}",
            )
    else:
        raise FilesystemError(
            ErrorCode.VALIDATION_ERROR,
            f"Unknown code type: '{code_type}'. "
            f"Supported: class, function, service, controller, module, "
            f"middleware, routes, dto",
        )

    is_valid, validation_error = generator.validate(generated_code)

    return GenerateCodeResponse(
        framework=generator.framework,
        language=generator.language,
        code_type=code_type,
        code=generated_code,
        validation_passed=is_valid,
        validation_errors=validation_error if not is_valid else None,
    )
