"""Happy path + security tests for files_append_text."""
from __future__ import annotations

from pathlib import Path

import pytest

from core.errors import ErrorCode, FilesystemError
from infrastructure.fs import writer
from shared.hashing import sha256_bytes


def _append(tmp_path: Path, rel: str, text: str, **kw):
    return writer.append_text(
        workspace_root=tmp_path,
        rel_path=rel,
        text=text,
        expected_sha256=kw.get("expected_sha256"),
        create=kw.get("create", False),
        encoding="utf-8",
        write_max_bytes=kw.get("write_max_bytes", 1_000_000),
        write_allowlist=("tests",),
        create_allowlist=("tests",),
    )


def test_append_preserves_existing_content(tmp_path: Path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "a.txt").write_text("hello\n")
    out = _append(tmp_path, "tests/a.txt", "world\n")
    assert (tmp_path / "tests" / "a.txt").read_text() == "hello\nworld\n"
    assert out["bytes_appended"] == 6


def test_append_creates_when_allowed(tmp_path: Path):
    (tmp_path / "tests").mkdir()
    _append(tmp_path, "tests/new.txt", "abc", create=True)
    assert (tmp_path / "tests" / "new.txt").read_text() == "abc"


def test_append_missing_without_create(tmp_path: Path):
    (tmp_path / "tests").mkdir()
    with pytest.raises(FilesystemError) as exc:
        _append(tmp_path, "tests/missing.txt", "x", create=False)
    assert exc.value.code == ErrorCode.NOT_FOUND


def test_append_outside_allowlist(tmp_path: Path):
    with pytest.raises(FilesystemError) as exc:
        _append(tmp_path, "src/a.txt", "x", create=True)
    assert exc.value.code == ErrorCode.CREATE_NOT_ALLOWED


def test_append_sha_guard(tmp_path: Path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "a.txt").write_text("data")
    with pytest.raises(FilesystemError) as exc:
        _append(tmp_path, "tests/a.txt", "x", expected_sha256="0" * 64)
    assert exc.value.code == ErrorCode.SHA_MISMATCH


def test_append_sha_guard_pass(tmp_path: Path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "a.txt").write_text("data")
    good = sha256_bytes(b"data")
    out = _append(tmp_path, "tests/a.txt", "!", expected_sha256=good)
    assert out["bytes_written"] == 5


def test_append_size_limit(tmp_path: Path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "a.txt").write_text("x" * 8)
    with pytest.raises(FilesystemError) as exc:
        _append(tmp_path, "tests/a.txt", "y" * 8, write_max_bytes=10)
    assert exc.value.code == ErrorCode.LIMIT_EXCEEDED
