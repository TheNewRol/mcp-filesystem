"""Robustness tests for the unified-diff patcher (reported failures)."""
from __future__ import annotations

from pathlib import Path

import pytest

from core.errors import ErrorCode, FilesystemError
from infrastructure.fs import patcher
from shared.hashing import sha256_bytes


def _apply(tmp_path: Path, rel: str, diff: str, content: bytes, **kw):
    sha = sha256_bytes(content)
    return patcher.apply_patch(
        workspace_root=tmp_path,
        rel_path=rel,
        unified_diff=diff,
        expected_sha256=kw.get("expected_sha256", sha),
        create_if_missing=kw.get("create_if_missing", False),
        dry_run=kw.get("dry_run", False),
        write_allowlist=("tests",),
        create_allowlist=("tests",),
    )


def test_hunk_without_ranges(tmp_path: Path):
    # Fallo 1: cabecera @@ sin rangos numericos debe aplicar igual.
    (tmp_path / "tests").mkdir()
    fp = tmp_path / "tests" / "a.txt"
    content = b"line1\nline2\nline3\n"
    fp.write_bytes(content)
    diff = "@@ @@\n line2\n+inserted\n"
    out = _apply(tmp_path, "tests/a.txt", diff, content)
    assert fp.read_text() == "line1\nline2\ninserted\nline3\n"
    assert out["bytes_written"] > 0


def test_context_with_accents(tmp_path: Path):
    # Fallo 2: contexto con tildes UTF-8 debe coincidir (no es byte-mismatch
    # cuando el diff trae las mismas tildes que el archivo).
    (tmp_path / "tests").mkdir()
    fp = tmp_path / "tests" / "doc.php"
    content = "// sincronizó homogénea\n// siguiente\n".encode("utf-8")
    fp.write_bytes(content)
    diff = (
        "@@ @@\n"
        " // sincronizó homogénea\n"
        "+// añadido con tildes áéí\n"
    )
    out = _apply(tmp_path, "tests/doc.php", diff, content)
    text = fp.read_text(encoding="utf-8")
    assert "// añadido con tildes áéí" in text
    assert out["bytes_written"] > 0


def test_crlf_tolerance(tmp_path: Path):
    # El archivo usa CRLF; el diff usa LF. Debe aplicar y preservar CRLF.
    (tmp_path / "tests").mkdir()
    fp = tmp_path / "tests" / "win.txt"
    content = b"a\r\nb\r\nc\r\n"
    fp.write_bytes(content)
    diff = "@@ @@\n b\n+inserted\n"
    _apply(tmp_path, "tests/win.txt", diff, content)
    assert fp.read_bytes() == b"a\r\nb\r\ninserted\r\nc\r\n"


def test_trailing_whitespace_tolerant_context(tmp_path: Path):
    # Linea de contexto difiere solo en espacios de cola: debe casar.
    (tmp_path / "tests").mkdir()
    fp = tmp_path / "tests" / "a.txt"
    content = b"keep   \nother\n"  # tres espacios al final de la 1a linea
    fp.write_bytes(content)
    diff = "@@ @@\n keep\n+added\n"  # contexto sin los espacios
    _apply(tmp_path, "tests/a.txt", diff, content)
    assert fp.read_text() == "keep   \nadded\nother\n"


def test_no_hunks_still_errors(tmp_path: Path):
    (tmp_path / "tests").mkdir()
    fp = tmp_path / "tests" / "a.txt"
    content = b"x\n"
    fp.write_bytes(content)
    with pytest.raises(FilesystemError) as exc:
        _apply(tmp_path, "tests/a.txt", "no diff here", content)
    assert exc.value.code == ErrorCode.PATCH_FAILED


def test_context_genuinely_wrong_fails(tmp_path: Path):
    # Si el contexto no existe en el archivo, debe fallar (no inventar).
    (tmp_path / "tests").mkdir()
    fp = tmp_path / "tests" / "a.txt"
    content = b"alpha\nbeta\n"
    fp.write_bytes(content)
    diff = "@@ @@\n nonexistent_line\n+x\n"
    with pytest.raises(FilesystemError) as exc:
        _apply(tmp_path, "tests/a.txt", diff, content)
    assert exc.value.code == ErrorCode.PATCH_FAILED


def test_ranged_header_still_works(tmp_path: Path):
    # Regresion: el formato clasico con rangos sigue funcionando.
    (tmp_path / "tests").mkdir()
    fp = tmp_path / "tests" / "a.txt"
    content = b"one\ntwo\nthree\n"
    fp.write_bytes(content)
    diff = "@@ -2,1 +2,2 @@\n two\n+twohalf\n"
    _apply(tmp_path, "tests/a.txt", diff, content)
    assert fp.read_text() == "one\ntwo\ntwohalf\nthree\n"


def test_sha_mismatch_guard(tmp_path: Path):
    (tmp_path / "tests").mkdir()
    fp = tmp_path / "tests" / "a.txt"
    content = b"data\n"
    fp.write_bytes(content)
    with pytest.raises(FilesystemError) as exc:
        _apply(tmp_path, "tests/a.txt", "@@ @@\n data\n+x\n", content,
               expected_sha256="0" * 64)
    assert exc.value.code == ErrorCode.SHA_MISMATCH
