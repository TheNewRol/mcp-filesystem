"""Tests for code generation infrastructure."""
from __future__ import annotations

import pytest
from src.infrastructure.code_generators import CodeGeneratorFactory
from src.infrastructure.code_generators.base import CodeGenerationRequest


class TestCodeGeneratorFactory:
    """Test factory for code generator selection."""

    def test_factory_initialization(self):
        """Test factory initializes with all generators."""
        factory = CodeGeneratorFactory()
        generators = factory.list_generators()
        assert len(generators) == 3
        frameworks = {g["framework"] for g in generators}
        assert frameworks == {"wordpress", "nestjs", "express"}

    def test_wordpress_generator(self):
        """Test retrieving WordPress PHP generator."""
        factory = CodeGeneratorFactory()
        gen = factory.get_generator("wordpress", "php")
        assert gen.framework == "wordpress"
        assert gen.language == "php"

    def test_nestjs_generator(self):
        """Test retrieving NestJS TypeScript generator."""
        factory = CodeGeneratorFactory()
        gen = factory.get_generator("nestjs", "typescript")
        assert gen.framework == "nestjs"
        assert gen.language == "typescript"

    def test_express_generator(self):
        """Test retrieving Express TypeScript generator."""
        factory = CodeGeneratorFactory()
        gen = factory.get_generator("express", "typescript")
        assert gen.framework == "express"
        assert gen.language == "typescript"

    def test_get_generator_without_language(self):
        """Test retrieving generator without specifying language."""
        factory = CodeGeneratorFactory()
        gen = factory.get_generator("wordpress")
        assert gen.framework == "wordpress"
        assert gen.language == "php"


class TestWordPressPHPGenerator:
    """Test WordPress PHP code generation."""

    def test_generate_class(self):
        """Test generating a WordPress PHP class."""
        factory = CodeGeneratorFactory()
        gen = factory.get_generator("wordpress")
        req = CodeGenerationRequest(
            name="MyClass",
            description="A test class",
            properties={"methods": []}
        )
        code = gen.generate_class(req)
        assert "class MyClass" in code
        assert "@package" in code
        assert "@version" in code

    def test_generate_function(self):
        """Test generating a WordPress PHP function."""
        factory = CodeGeneratorFactory()
        gen = factory.get_generator("wordpress")
        req = CodeGenerationRequest(
            name="my_function",
            description="Does something",
            properties={}
        )
        code = gen.generate_function(req)
        assert "function my_function" in code


class TestNestJSGenerator:
    """Test NestJS TypeScript code generation."""

    def test_generate_class(self):
        """Test generating a NestJS class."""
        factory = CodeGeneratorFactory()
        gen = factory.get_generator("nestjs")
        req = CodeGenerationRequest(
            name="UserService",
            description="Manages user operations",
            properties={"methods": []}
        )
        code = gen.generate_class(req)
        assert "@Injectable()" in code
        assert "export class UserService" in code

    def test_generate_controller(self):
        """Test generating a NestJS controller."""
        factory = CodeGeneratorFactory()
        gen = factory.get_generator("nestjs")
        req = CodeGenerationRequest(
            name="UserController",
            description="User API endpoints",
            properties={
                "service_class": "UserService",
                "service_file": "user",
                "service_variable": "userService",
                "route_prefix": "users",
                "endpoints": [],
            }
        )
        code = gen.generate_controller(req)
        assert "@Controller" in code
        assert "export class UserController" in code

    def test_generate_dto(self):
        """Test generating a NestJS DTO."""
        factory = CodeGeneratorFactory()
        gen = factory.get_generator("nestjs")
        req = CodeGenerationRequest(
            name="CreateUserDto",
            description="DTO for creating a user",
            properties={"fields": []}
        )
        code = gen.generate_dto(req)
        assert "export class CreateUserDto" in code


class TestExpressGenerator:
    """Test Express TypeScript code generation."""

    def test_generate_class(self):
        """Test generating an Express service."""
        factory = CodeGeneratorFactory()
        gen = factory.get_generator("express")
        req = CodeGenerationRequest(
            name="UserService",
            description="User business logic",
            properties={"methods": []}
        )
        code = gen.generate_class(req)
        assert "export class UserService" in code

    def test_generate_controller(self):
        """Test generating an Express controller."""
        factory = CodeGeneratorFactory()
        gen = factory.get_generator("express")
        req = CodeGenerationRequest(
            name="UserController",
            description="User route handlers",
            properties={"methods": []}
        )
        code = gen.generate_controller(req)
        assert "export class UserController" in code

    def test_generate_middleware(self):
        """Test generating an Express middleware."""
        factory = CodeGeneratorFactory()
        gen = factory.get_generator("express")
        req = CodeGenerationRequest(
            name="auth_middleware",
            description="Authentication middleware",
            properties={}
        )
        code = gen.generate_middleware(req)
        assert "export const authMiddleware" in code


class TestCodeGenerationIntegration:
    """Integration tests for code generation."""

    def test_all_frameworks_generate_classes(self):
        """Test all frameworks can generate classes."""
        factory = CodeGeneratorFactory()
        for gen_info in factory.list_generators():
            gen = factory.get_generator(gen_info["framework"], gen_info["language"])
            req = CodeGenerationRequest(
                name="TestClass",
                description="Test",
                properties={"methods": []},
            )
            code = gen.generate_class(req)
            assert len(code) > 0
            assert "TestClass" in code

    def test_all_frameworks_generate_functions(self):
        """Test all frameworks can generate functions."""
        factory = CodeGeneratorFactory()
        for gen_info in factory.list_generators():
            gen = factory.get_generator(gen_info["framework"], gen_info["language"])
            req = CodeGenerationRequest(
                name="testFunc",
                description="Test",
                properties={},
            )
            code = gen.generate_function(req)
            assert len(code) > 0
