from __future__ import annotations

import pytest

from core.errors import ErrorCode, FilesystemError
from shared.allowlist import (
    ensure_create_allowed,
    ensure_write_allowed,
    ensure_not_denied,
)


def test_ensure_not_denied_blocks_denylist():
    with pytest.raises(FilesystemError) as exc:
        ensure_not_denied(".git/config")
    assert exc.value.code == ErrorCode.PATH_DENIED


def test_ensure_write_allowed_under_prefix():
    ensure_write_allowed("tests/new_file.py", ("tests",))


def test_ensure_write_allowed_outside_prefix():
    with pytest.raises(FilesystemError) as exc:
        ensure_write_allowed("src/main.py", ("tests",))
    assert exc.value.code == ErrorCode.WRITE_NOT_ALLOWED


def test_ensure_create_allowed_outside_prefix():
    with pytest.raises(FilesystemError) as exc:
        ensure_create_allowed("src/x.py", ("tests",))
    assert exc.value.code == ErrorCode.CREATE_NOT_ALLOWED


def test_dot_prefix_allows_everything():
    ensure_write_allowed("src/anything.py", (".",))
