"""Tests for tool introspection."""
from __future__ import annotations

import json
from pathlib import Path

from src.core.config import Settings
from src.features.list_tools.handler import handle


class TestListToolsHandler:
    """Test tool introspection handler."""

    def test_list_all_tools(self):
        """Test listing all available tools."""
        settings = Settings.load()
        result = handle(settings)

        assert result["ok"] is True
        assert "tools" in result["data"]
        assert result["data"]["count"] > 0
        assert len(result["data"]["tools"]) == result["data"]["count"]

    def test_tools_have_required_fields(self):
        """Test that all tools have required schema fields."""
        settings = Settings.load()
        result = handle(settings)

        for tool in result["data"]["tools"]:
            assert "name" in tool
            assert "description" in tool
            assert tool["name"].startswith("files_")
            assert len(tool["description"]) > 0

    def test_categories_are_consistent(self):
        """Test that categories match actual tools."""
        settings = Settings.load()
        result = handle(settings)

        categories = result["data"]["categories"]
        all_tools = {t["name"] for t in result["data"]["tools"]}
        category_tools = set()

        for category, tools in categories.items():
            for tool_name in tools:
                assert tool_name in all_tools
                category_tools.add(tool_name)

        # Most tools should be in a category
        assert len(category_tools) > 0

    def test_error_codes_present(self):
        """Test that error codes are documented."""
        settings = Settings.load()
        result = handle(settings)

        error_codes = result["data"]["error_codes"]
        assert isinstance(error_codes, dict)
        assert len(error_codes) > 0

        # Check canonical error codes exist
        canonical = [
            "VALIDATION_ERROR",
            "NOT_FOUND",
            "IO_ERROR",
            "PERMISSION_DENIED",
            "INTERNAL_ERROR",
        ]
        for code in canonical:
            assert code in error_codes

    def test_filter_by_category_read(self):
        """Test filtering by 'read' category."""
        settings = Settings.load()
        result = handle(settings, filter="read")

        assert result["ok"] is True
        assert result["data"]["count"] > 0
        for tool in result["data"]["tools"]:
            assert "read" in tool["name"].lower() or tool["name"] in [
                "files_list_dir",
                "files_find",
                "files_glob",
                "files_stat",
                "files_read_raw",
                "files_read_lines",
                "files_read_bytes_base64",
                "files_read_image",
                "files_snapshot",
                "files_extract_docstrings",
                "files_extract_sql_schema",
                "files_info",
                "files_list_tools",
            ]

    def test_filter_by_category_write(self):
        """Test filtering by 'write' category."""
        settings = Settings.load()
        result = handle(settings, filter="write")

        assert result["ok"] is True
        assert result["data"]["count"] > 0
        tool_names = {t["name"] for t in result["data"]["tools"]}
        assert any("write" in name or "delete" in name or "move" in name or "copy" in name
                   for name in tool_names)

    def test_filter_by_category_generate(self):
        """Test filtering by 'generate' category."""
        settings = Settings.load()
        result = handle(settings, filter="generate")

        assert result["ok"] is True
        assert result["data"]["count"] >= 1
        assert any(t["name"] == "files_generate_code" for t in result["data"]["tools"])

    def test_filter_by_tool_name_pattern(self):
        """Test filtering by tool name pattern."""
        settings = Settings.load()
        result = handle(settings, filter="search")

        assert result["ok"] is True
        for tool in result["data"]["tools"]:
            assert "search" in tool["name"].lower()

    def test_schema_file_exists(self):
        """Test that tools.schema.json file exists and is valid."""
        schema_path = Path(__file__).parent.parent / "tools.schema.json"
        assert schema_path.exists()

        with open(schema_path, "r") as f:
            schema = json.load(f)

        assert "tools" in schema
        assert "error_codes" in schema
        assert "categories" in schema
        assert "version" in schema
        assert "server" in schema

    def test_response_includes_metadata(self):
        """Test that response includes timing metadata."""
        settings = Settings.load()
        result = handle(settings)

        assert "meta" in result
        assert "duration_ms" in result["meta"]
        assert result["meta"]["duration_ms"] >= 0
