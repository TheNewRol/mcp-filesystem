"""Minimal logging setup. Defaults to stderr at ERROR."""
from __future__ import annotations

import logging
import sys


def configure(level: str = "ERROR") -> logging.Logger:
    logger = logging.getLogger("mcp_filesystem")
    if logger.handlers:
        return logger
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
    logger.addHandler(handler)
    logger.setLevel(getattr(logging, level.upper(), logging.ERROR))
    logger.propagate = False
    return logger


def get_logger(name: str | None = None) -> logging.Logger:
    base = logging.getLogger("mcp_filesystem")
    return base.getChild(name) if name else base
