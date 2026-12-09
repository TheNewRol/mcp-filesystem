from __future__ import annotations

from pathlib import Path

import pytest

from core.errors import ErrorCode, FilesystemError
from shared.paths import (
    norm_rel,
    is_workspace_root,
    resolve_in_workspace,
    to_workspace_rel,
)


def test_norm_rel():
    assert norm_rel(".") == ""
    assert norm_rel("./a/b") == "a/b"
    assert norm_rel("a\\b") == "a/b"


def test_is_workspace_root():
    assert is_workspace_root(".") is True
    assert is_workspace_root("") is True
    assert is_workspace_root("a") is False


def test_resolve_inside(tmp_path: Path):
    (tmp_path / "x").mkdir()
    p = resolve_in_workspace(tmp_path, "x")
    assert p == (tmp_path / "x").resolve()


def test_resolve_rejects_absolute(tmp_path: Path):
    with pytest.raises(FilesystemError) as exc:
        resolve_in_workspace(tmp_path, "/etc/passwd")
    assert exc.value.code == ErrorCode.PATH_OUTSIDE_ROOT


def test_resolve_rejects_escape(tmp_path: Path):
    with pytest.raises(FilesystemError) as exc:
        resolve_in_workspace(tmp_path, "../outside")
    assert exc.value.code == ErrorCode.PATH_OUTSIDE_ROOT


def test_to_workspace_rel(tmp_path: Path):
    (tmp_path / "a" / "b").mkdir(parents=True)
    rel = to_workspace_rel(tmp_path, tmp_path / "a" / "b")
    assert rel == "a/b"
