"""Apply unified-diff patches with SHA-256 expected guard.

Robustez del parser (fallos reportados):
  - Acepta cabeceras de hunk ``@@`` sin rangos numericos (``@@ @@``):
    la posicion se infiere localizando las lineas de contexto/borrado en el
    archivo, no del numero declarado.
  - Normaliza finales de linea (CRLF/CR -> LF) antes de comparar contexto,
    de modo que un diff con EOL distinto al del archivo aplica igual.
  - Comparacion de contexto tolerante al whitespace de cola: una diferencia
    solo en espacios finales no invalida el match (controlable; el contenido
    significativo debe coincidir byte a byte tras decodificar UTF-8).
"""
from __future__ import annotations

import re
from pathlib import Path

from core.errors import ErrorCode, FilesystemError
from shared.allowlist import (
    ensure_create_allowed,
    ensure_write_allowed,
)
from shared.hashing import sha256_bytes
from shared.paths import resolve_in_workspace

# Cabecera de hunk con rangos opcionales: "@@ -1,3 +1,4 @@" o "@@ @@" pelado.
_HUNK_RE = re.compile(r"^@@(?:\s+-(\d+)(?:,(\d+))?\s+\+(\d+)(?:,(\d+))?)?\s*@@")


def _strip_prefix(path: str) -> str:
    path = path.strip()
    if path.startswith(("a/", "b/")):
        return path[2:]
    return path


def _normalize_eol(text: str) -> str:
    """Colapsa CRLF y CR sueltos a LF para comparacion estable."""
    return text.replace("\r\n", "\n").replace("\r", "\n")


def _parse_unified_diff(
    unified_diff: str,
) -> tuple[str | None, list[tuple[int | None, list[str]]]]:
    """Parsea el diff. old_start es None cuando la cabecera no trae rango."""
    lines = _normalize_eol(unified_diff).split("\n")
    # Recorta lineas vacias al final: son el trailing del split de un diff que
    # termina en '\n', no contenido de hunk.
    while lines and lines[-1] == "":
        lines.pop()
    target: str | None = None
    hunks: list[tuple[int | None, list[str]]] = []
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("+++ "):
            target = _strip_prefix(ln[4:].strip())
            i += 1
            continue
        if ln.startswith("@@"):
            m = _HUNK_RE.match(ln)
            if not m:
                raise FilesystemError(ErrorCode.PATCH_FAILED, "Invalid hunk header.")
            old_start = int(m.group(1)) if m.group(1) is not None else None
            i += 1
            body: list[str] = []
            while i < len(lines):
                bl = lines[i]
                if bl.startswith("@@"):
                    break
                if bl.startswith(("--- ", "+++ ")):
                    break
                if bl.startswith((" ", "+", "-", "\\")):
                    body.append(bl)
                    i += 1
                    continue
                if bl == "":
                    # Linea de contexto vacia (el trailing ya se recorto arriba).
                    # Muchos generadores omiten el espacio de prefijo en lineas
                    # en blanco; la tratamos como contexto vacio.
                    body.append(" ")
                    i += 1
                    continue
                raise FilesystemError(ErrorCode.PATCH_FAILED, "Invalid diff line.")
            hunks.append((old_start, body))
            continue
        i += 1
    if not hunks:
        raise FilesystemError(ErrorCode.PATCH_FAILED, "No hunks found in unified diff.")
    return target, hunks


def _ctx_equal(a: str, b: str) -> bool:
    """Igualdad de linea de contexto tolerante a whitespace de cola."""
    return a == b or a.rstrip() == b.rstrip()


def _hunk_anchor_lines(hunk_lines: list[str]) -> list[str]:
    """Lineas que deben existir en el original (contexto + borrados)."""
    out: list[str] = []
    for hl in hunk_lines:
        if hl.startswith("\\"):
            continue
        tag = hl[:1]
        if tag in (" ", "-"):
            out.append(hl[1:])
    return out


def _locate_hunk(old_lines: list[str], anchors: list[str], search_from: int) -> int:
    """Encuentra el indice donde empieza el bloque de anclas (0-based).

    Usado cuando la cabecera @@ no trae rango. Busca la primera coincidencia
    a partir de ``search_from``. Si no hay anclas, ancla en search_from.
    """
    if not anchors:
        return search_from
    n = len(anchors)
    for start in range(search_from, len(old_lines) - n + 1):
        if all(_ctx_equal(old_lines[start + k], anchors[k]) for k in range(n)):
            return start
    raise FilesystemError(
        ErrorCode.PATCH_FAILED,
        "Could not locate hunk context in target file.",
    )


def _apply_hunks(
    old_text: str, hunks: list[tuple[int | None, list[str]]]
) -> str:
    old_lines = old_text.split("\n")
    new_lines: list[str] = []
    old_i = 0
    for old_start, hunk_lines in hunks:
        if old_start is not None:
            start_idx = max(0, old_start - 1)
        else:
            anchors = _hunk_anchor_lines(hunk_lines)
            start_idx = _locate_hunk(old_lines, anchors, old_i)
        if start_idx < old_i:
            raise FilesystemError(
                ErrorCode.PATCH_FAILED, "Overlapping hunks are not supported."
            )
        new_lines.extend(old_lines[old_i:start_idx])
        old_i = start_idx
        for hl in hunk_lines:
            if hl.startswith("\\"):
                continue
            tag = hl[:1]
            content = hl[1:]
            if tag == " ":
                if old_i >= len(old_lines) or not _ctx_equal(old_lines[old_i], content):
                    raise FilesystemError(
                        ErrorCode.PATCH_FAILED,
                        "Context mismatch while applying diff.",
                    )
                new_lines.append(old_lines[old_i])
                old_i += 1
            elif tag == "-":
                if old_i >= len(old_lines) or not _ctx_equal(old_lines[old_i], content):
                    raise FilesystemError(
                        ErrorCode.PATCH_FAILED,
                        "Delete mismatch while applying diff.",
                    )
                old_i += 1
            elif tag == "+":
                new_lines.append(content)
            else:
                raise FilesystemError(ErrorCode.PATCH_FAILED, "Invalid hunk line.")
    new_lines.extend(old_lines[old_i:])
    ends_with_nl = old_text.endswith("\n") or old_text == ""
    body = "\n".join(new_lines)
    if ends_with_nl and new_lines and not body.endswith("\n"):
        body += "\n"
    return body


def apply_patch(
    workspace_root: Path,
    rel_path: str,
    unified_diff: str,
    expected_sha256: str,
    create_if_missing: bool,
    dry_run: bool,
    write_allowlist: tuple[str, ...],
    create_allowlist: tuple[str, ...],
) -> dict:
    fp = resolve_in_workspace(workspace_root, rel_path)
    if fp.exists():
        if not fp.is_file():
            raise FilesystemError(
                ErrorCode.VALIDATION_ERROR, "Target exists but is not a file."
            )
        ensure_write_allowed(rel_path, write_allowlist)
        old = fp.read_bytes()
    else:
        if not create_if_missing:
            raise FilesystemError(
                ErrorCode.NOT_FOUND,
                "File does not exist. Set create_if_missing=true to create.",
            )
        ensure_create_allowed(rel_path, create_allowlist)
        ensure_write_allowed(rel_path, write_allowlist)
        old = b""
    actual = sha256_bytes(old)
    if expected_sha256 != actual:
        raise FilesystemError(
            ErrorCode.SHA_MISMATCH,
            f"SHA mismatch. expected={expected_sha256} actual={actual}",
        )
    _target, hunks = _parse_unified_diff(unified_diff)
    try:
        old_text = old.decode("utf-8")
    except UnicodeDecodeError as e:
        raise FilesystemError(
            ErrorCode.PATCH_FAILED, "Target is not UTF-8 text; binary patch unsupported."
        ) from e
    # Normalizamos EOL del original para comparar; preservamos el byte de cola.
    crlf = "\r\n" in old_text
    norm_old = _normalize_eol(old_text)
    new_text = _apply_hunks(norm_old, hunks)
    if crlf:
        new_text = new_text.replace("\n", "\r\n")
    new_bytes = new_text.encode("utf-8")
    if not dry_run:
        fp.parent.mkdir(parents=True, exist_ok=True)
        fp.write_bytes(new_bytes)
    return {
        "path": rel_path,
        "old_sha256": actual,
        "new_sha256": sha256_bytes(new_bytes),
        "bytes_written": 0 if dry_run else len(new_bytes),
        "dry_run": dry_run,
    }
