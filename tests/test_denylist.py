from __future__ import annotations

import pytest

from shared.denylist import is_denied


@pytest.mark.parametrize("path,expected", [
    (".git/config", True),
    (".git", True),
    (".env", True),
    (".env.production", True),
    ("vendor/foo", True),
    ("node_modules/bar", True),
    ("storage/x", True),
    ("secrets/k", True),
    ("foo.key", True),
    ("foo.pem", True),
    ("src/main.py", False),
    ("README.md", False),
    ("tests/test_a.py", False),
])
def test_is_denied(path, expected):
    assert is_denied(path) == expected
