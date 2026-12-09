"""Template loader for Jinja2 code generation."""
from __future__ import annotations

from jinja2 import Environment, DictLoader
from pathlib import Path


class TemplateLoader:
    """Manages Jinja2 templates for code generation."""

    def __init__(self, templates: dict[str, str] | None = None):
        """Initialize template loader.

        Args:
            templates: Dictionary of template_name -> template_content
        """
        self.templates = templates or {}
        self.env = Environment(
            loader=DictLoader(self.templates),
            trim_blocks=True,
            lstrip_blocks=True,
        )

    def render(self, template_name: str, **context) -> str:
        """Render a template with context.

        Args:
            template_name: Name of template to render
            **context: Template context variables

        Returns:
            Rendered template string
        """
        template = self.env.get_template(template_name)
        return template.render(**context)

    def add_template(self, name: str, content: str) -> None:
        """Add a new template.

        Args:
            name: Template name
            content: Template content (Jinja2)
        """
        self.templates[name] = content
        self.env = Environment(
            loader=DictLoader(self.templates),
            trim_blocks=True,
            lstrip_blocks=True,
        )
