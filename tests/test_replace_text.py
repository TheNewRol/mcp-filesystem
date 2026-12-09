"""Happy path + security tests for files_replace (exact string replace)."""
from __future__ import annotations

from pathlib import Path

import pytest

from core.errors import ErrorCode, FilesystemError
from infrastructure.fs import writer
from shared.hashing import sha256_bytes


def _replace(tmp_path: Path, rel: str, search: str, replace: str, **kw):
    return writer.replace_in_file(
        workspace_root=tmp_path,
        rel_path=rel,
        search=search,
        replace=replace,
        expected_count=kw.get("expected_count"),
        expected_sha256=kw.get("expected_sha256"),
        encoding="utf-8",
        write_max_bytes=kw.get("write_max_bytes", 1_000_000),
        write_allowlist=("tests",),
    )


def test_replace_single_occurrence(tmp_path: Path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "a.txt").write_text("foo bar baz")
    out = _replace(tmp_path, "tests/a.txt", "bar", "BAR")
    assert (tmp_path / "tests" / "a.txt").read_text() == "foo BAR baz"
    assert out["replacements"] == 1


def test_replace_accented_text(tmp_path: Path):
    # El caso que rompia apply_patch: contexto con tildes UTF-8.
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "doc.php").write_text(
        "// se sincronizo el post\n", encoding="utf-8"
    )
    out = _replace(
        tmp_path, "tests/doc.php",
        "// se sincronizo el post", "// se sincronizó el post",
    )
    assert out["replacements"] == 1
    assert (tmp_path / "tests" / "doc.php").read_text(encoding="utf-8") == (
        "// se sincronizó el post\n"
    )


def test_replace_wrong_count_aborts(tmp_path: Path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "a.txt").write_text("x x x")
    with pytest.raises(FilesystemError) as exc:
        _replace(tmp_path, "tests/a.txt", "x", "y")  # default expects 1, finds 3
    assert exc.value.code == ErrorCode.VALIDATION_ERROR
    # No debe escribir nada.
    assert (tmp_path / "tests" / "a.txt").read_text() == "x x x"


def test_replace_explicit_count(tmp_path: Path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "a.txt").write_text("x x x")
    out = _replace(tmp_path, "tests/a.txt", "x", "y", expected_count=3)
    assert out["replacements"] == 3
    assert (tmp_path / "tests" / "a.txt").read_text() == "y y y"


def test_replace_not_found_string(tmp_path: Path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "a.txt").write_text("hello")
    with pytest.raises(FilesystemError) as exc:
        _replace(tmp_path, "tests/a.txt", "nope", "x")
    assert exc.value.code == ErrorCode.VALIDATION_ERROR


def test_replace_empty_search_rejected(tmp_path: Path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "a.txt").write_text("hello")
    with pytest.raises(FilesystemError) as exc:
        _replace(tmp_path, "tests/a.txt", "", "x")
    assert exc.value.code == ErrorCode.VALIDATION_ERROR


def test_replace_outside_allowlist(tmp_path: Path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "a.txt").write_text("foo")
    with pytest.raises(FilesystemError) as exc:
        _replace(tmp_path, "src/a.txt", "foo", "bar")
    assert exc.value.code == ErrorCode.WRITE_NOT_ALLOWED


def test_replace_sha_guard(tmp_path: Path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "a.txt").write_text("foo")
    with pytest.raises(FilesystemError) as exc:
        _replace(tmp_path, "tests/a.txt", "foo", "bar", expected_sha256="0" * 64)
    assert exc.value.code == ErrorCode.SHA_MISMATCH


def test_replace_sha_guard_pass(tmp_path: Path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "a.txt").write_text("foo")
    out = _replace(
        tmp_path, "tests/a.txt", "foo", "bar",
        expected_sha256=sha256_bytes(b"foo"),
    )
    assert out["replacements"] == 1


def test_replace_missing_file(tmp_path: Path):
    (tmp_path / "tests").mkdir()
    with pytest.raises(FilesystemError) as exc:
        _replace(tmp_path, "tests/missing.txt", "a", "b")
    assert exc.value.code == ErrorCode.NOT_FOUND
