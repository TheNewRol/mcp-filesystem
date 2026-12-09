"""Happy path + security tests for destructive operations."""
from __future__ import annotations

from pathlib import Path

import pytest

from core.errors import ErrorCode, FilesystemError
from infrastructure.fs import writer


def test_write_text_happy(tmp_path: Path):
    (tmp_path / "tests").mkdir()
    out = writer.write_text(
        workspace_root=tmp_path,
        rel_path="tests/a.txt",
        text="hello",
        expected_sha256=None,
        create=True,
        encoding="utf-8",
        write_max_bytes=1_000_000,
        write_allowlist=("tests",),
        create_allowlist=("tests",),
    )
    assert out["bytes_written"] == 5
    assert (tmp_path / "tests" / "a.txt").read_text() == "hello"


def test_write_text_outside_allowlist(tmp_path: Path):
    with pytest.raises(FilesystemError) as exc:
        writer.write_text(
            workspace_root=tmp_path,
            rel_path="src/a.txt",
            text="hi",
            expected_sha256=None,
            create=True,
            encoding="utf-8",
            write_max_bytes=1_000_000,
            write_allowlist=("tests",),
            create_allowlist=("tests",),
        )
    assert exc.value.code == ErrorCode.CREATE_NOT_ALLOWED


def test_write_text_size_limit(tmp_path: Path):
    (tmp_path / "tests").mkdir()
    with pytest.raises(FilesystemError) as exc:
        writer.write_text(
            workspace_root=tmp_path,
            rel_path="tests/big.txt",
            text="x" * 100,
            expected_sha256=None,
            create=True,
            encoding="utf-8",
            write_max_bytes=10,
            write_allowlist=("tests",),
            create_allowlist=("tests",),
        )
    assert exc.value.code == ErrorCode.LIMIT_EXCEEDED


def test_delete_dir_refuses_workspace_root(tmp_path: Path):
    with pytest.raises(FilesystemError) as exc:
        writer.delete_dir(
            workspace_root=tmp_path,
            rel_path=".",
            recursive=True,
            missing_ok=False,
            write_allowlist=(".",),
        )
    assert exc.value.code == ErrorCode.VALIDATION_ERROR


def test_delete_dir_blocks_denied_subtree(tmp_path: Path):
    (tmp_path / "tests" / ".git").mkdir(parents=True)
    (tmp_path / "tests" / ".git" / "HEAD").write_text("ref")
    with pytest.raises(FilesystemError) as exc:
        writer.delete_dir(
            workspace_root=tmp_path,
            rel_path="tests",
            recursive=True,
            missing_ok=False,
            write_allowlist=("tests",),
        )
    assert exc.value.code == ErrorCode.PATH_DENIED


def test_write_text_sha_mismatch(tmp_path: Path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "a.txt").write_text("old")
    with pytest.raises(FilesystemError) as exc:
        writer.write_text(
            workspace_root=tmp_path,
            rel_path="tests/a.txt",
            text="new",
            expected_sha256="0" * 64,
            create=False,
            encoding="utf-8",
            write_max_bytes=1_000_000,
            write_allowlist=("tests",),
            create_allowlist=("tests",),
        )
    assert exc.value.code == ErrorCode.SHA_MISMATCH
