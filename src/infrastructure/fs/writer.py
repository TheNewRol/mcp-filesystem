"""Write, mkdir, delete, move, copy operations."""
from __future__ import annotations

import base64
import shutil
from pathlib import Path

from core.errors import ErrorCode, FilesystemError
from shared.allowlist import (
    ensure_create_allowed,
    ensure_write_allowed,
)
from shared.denylist import is_denied
from shared.hashing import sha256_bytes, sha256_file
from shared.paths import (
    is_workspace_root,
    resolve_in_workspace,
    to_workspace_rel,
)


def _validate_tree(
    workspace_root: Path,
    dir_path: Path,
    max_entries: int = 20_000,
) -> None:
    count = 0
    for p in dir_path.rglob("*"):
        count += 1
        if count > max_entries:
            raise FilesystemError(ErrorCode.LIMIT_EXCEEDED, "Directory tree too large.")
        if p.is_symlink():
            raise FilesystemError(
                ErrorCode.VALIDATION_ERROR,
                "Symlinks are not supported for directory operations.",
            )
        try:
            rel = to_workspace_rel(workspace_root, p)
        except Exception as e:
            raise FilesystemError(
                ErrorCode.PATH_OUTSIDE_ROOT, "Path is outside workspace root."
            ) from e
        if is_denied(rel):
            raise FilesystemError(
                ErrorCode.PATH_DENIED, "Directory contains denied paths."
            )


def mkdir_dir(
    workspace_root: Path,
    rel_path: str,
    parents: bool,
    exist_ok: bool,
    create_allowlist: tuple[str, ...],
) -> dict:
    ensure_create_allowed(rel_path, create_allowlist)
    fp = resolve_in_workspace(workspace_root, rel_path)
    fp.mkdir(parents=parents, exist_ok=exist_ok)
    return {"path": to_workspace_rel(workspace_root, fp), "created": True}


def write_text(
    workspace_root: Path,
    rel_path: str,
    text: str,
    expected_sha256: str | None,
    create: bool,
    encoding: str,
    write_max_bytes: int,
    write_allowlist: tuple[str, ...],
    create_allowlist: tuple[str, ...],
) -> dict:
    fp = resolve_in_workspace(workspace_root, rel_path)
    if fp.exists():
        if not fp.is_file():
            raise FilesystemError(ErrorCode.VALIDATION_ERROR, "Target is not a file.")
        ensure_write_allowed(rel_path, write_allowlist)
        old_sha = sha256_file(fp)
    else:
        if not create:
            raise FilesystemError(
                ErrorCode.NOT_FOUND,
                "File does not exist. Set create=true to create.",
            )
        ensure_create_allowed(rel_path, create_allowlist)
        ensure_write_allowed(rel_path, write_allowlist)
        old_sha = sha256_bytes(b"")
    if expected_sha256 is not None and expected_sha256 != old_sha:
        raise FilesystemError(
            ErrorCode.SHA_MISMATCH,
            f"SHA mismatch. expected={expected_sha256} actual={old_sha}",
        )
    new_bytes = text.encode(encoding)
    if len(new_bytes) > write_max_bytes:
        raise FilesystemError(
            ErrorCode.LIMIT_EXCEEDED,
            f"Write exceeds WRITE_MAX_BYTES ({write_max_bytes}).",
        )
    fp.parent.mkdir(parents=True, exist_ok=True)
    fp.write_bytes(new_bytes)
    return {
        "path": rel_path,
        "old_sha256": old_sha,
        "new_sha256": sha256_bytes(new_bytes),
        "bytes_written": len(new_bytes),
    }


def append_text(
    workspace_root: Path,
    rel_path: str,
    text: str,
    expected_sha256: str | None,
    create: bool,
    encoding: str,
    write_max_bytes: int,
    write_allowlist: tuple[str, ...],
    create_allowlist: tuple[str, ...],
) -> dict:
    """Append `text` al final del archivo sin reescribir su contenido previo.

    Resuelve la carencia reportada (habia que usar `cat >>`): permite anadir
    al final sin reenviar todo el archivo. El guard `expected_sha256` (si se
    da) se valida contra el contenido ACTUAL antes de anexar.
    """
    fp = resolve_in_workspace(workspace_root, rel_path)
    if fp.exists():
        if not fp.is_file():
            raise FilesystemError(ErrorCode.VALIDATION_ERROR, "Target is not a file.")
        ensure_write_allowed(rel_path, write_allowlist)
        old = fp.read_bytes()
        old_sha = sha256_bytes(old)
    else:
        if not create:
            raise FilesystemError(
                ErrorCode.NOT_FOUND,
                "File does not exist. Set create=true to create.",
            )
        ensure_create_allowed(rel_path, create_allowlist)
        ensure_write_allowed(rel_path, write_allowlist)
        old = b""
        old_sha = sha256_bytes(b"")
    if expected_sha256 is not None and expected_sha256 != old_sha:
        raise FilesystemError(
            ErrorCode.SHA_MISMATCH,
            f"SHA mismatch. expected={expected_sha256} actual={old_sha}",
        )
    appended = text.encode(encoding)
    new_bytes = old + appended
    if len(new_bytes) > write_max_bytes:
        raise FilesystemError(
            ErrorCode.LIMIT_EXCEEDED,
            f"Append would exceed WRITE_MAX_BYTES ({write_max_bytes}).",
        )
    fp.parent.mkdir(parents=True, exist_ok=True)
    fp.write_bytes(new_bytes)
    return {
        "path": rel_path,
        "old_sha256": old_sha,
        "new_sha256": sha256_bytes(new_bytes),
        "bytes_appended": len(appended),
        "bytes_written": len(new_bytes),
    }


def replace_in_file(
    workspace_root: Path,
    rel_path: str,
    search: str,
    replace: str,
    expected_count: int | None,
    expected_sha256: str | None,
    encoding: str,
    write_max_bytes: int,
    write_allowlist: tuple[str, ...],
) -> dict:
    """Reemplazo de cadena exacta (literal, no regex) con anclas de conteo.

    Edicion puntual robusta sin reescribir el archivo entero ni depender del
    parser de diffs. La coincidencia es byte-a-byte sobre el texto decodificado
    UTF-8 (tildes incluidas). Por defecto exige que `search` aparezca exactamente
    una vez; `expected_count` permite N reemplazos deterministas. Si el numero de
    ocurrencias no coincide, falla SIN escribir (operacion atomica).
    """
    if search == "":
        raise FilesystemError(
            ErrorCode.VALIDATION_ERROR, "`search` must not be empty."
        )
    fp = resolve_in_workspace(workspace_root, rel_path)
    if not fp.exists():
        raise FilesystemError(ErrorCode.NOT_FOUND, "File not found.")
    if not fp.is_file():
        raise FilesystemError(ErrorCode.VALIDATION_ERROR, "Target is not a file.")
    ensure_write_allowed(rel_path, write_allowlist)
    old = fp.read_bytes()
    old_sha = sha256_bytes(old)
    if expected_sha256 is not None and expected_sha256 != old_sha:
        raise FilesystemError(
            ErrorCode.SHA_MISMATCH,
            f"SHA mismatch. expected={expected_sha256} actual={old_sha}",
        )
    try:
        text = old.decode(encoding)
    except UnicodeDecodeError as e:
        raise FilesystemError(
            ErrorCode.VALIDATION_ERROR,
            f"Target is not valid {encoding}; cannot do text replace.",
        ) from e
    found = text.count(search)
    want = expected_count if expected_count is not None else 1
    if found != want:
        raise FilesystemError(
            ErrorCode.VALIDATION_ERROR,
            f"Expected {want} occurrence(s) of search string, found {found}. "
            "No changes written.",
        )
    new_text = text.replace(search, replace)
    new_bytes = new_text.encode(encoding)
    if len(new_bytes) > write_max_bytes:
        raise FilesystemError(
            ErrorCode.LIMIT_EXCEEDED,
            f"Replace would exceed WRITE_MAX_BYTES ({write_max_bytes}).",
        )
    fp.write_bytes(new_bytes)
    return {
        "path": rel_path,
        "old_sha256": old_sha,
        "new_sha256": sha256_bytes(new_bytes),
        "replacements": found,
        "bytes_written": len(new_bytes),
    }


def write_bytes_b64(
    workspace_root: Path,
    rel_path: str,
    data_base64: str,
    expected_sha256: str | None,
    create: bool,
    write_max_bytes: int,
    write_allowlist: tuple[str, ...],
    create_allowlist: tuple[str, ...],
) -> dict:
    fp = resolve_in_workspace(workspace_root, rel_path)
    try:
        data = base64.b64decode(data_base64, validate=True)
    except Exception as e:
        raise FilesystemError(ErrorCode.VALIDATION_ERROR, "Invalid base64 data.") from e
    if len(data) > write_max_bytes:
        raise FilesystemError(
            ErrorCode.LIMIT_EXCEEDED,
            f"Write exceeds WRITE_MAX_BYTES ({write_max_bytes}).",
        )
    if fp.exists():
        if not fp.is_file():
            raise FilesystemError(ErrorCode.VALIDATION_ERROR, "Target is not a file.")
        ensure_write_allowed(rel_path, write_allowlist)
        old_sha = sha256_file(fp)
    else:
        if not create:
            raise FilesystemError(
                ErrorCode.NOT_FOUND,
                "File does not exist. Set create=true to create.",
            )
        ensure_create_allowed(rel_path, create_allowlist)
        ensure_write_allowed(rel_path, write_allowlist)
        old_sha = sha256_bytes(b"")
    if expected_sha256 is not None and expected_sha256 != old_sha:
        raise FilesystemError(
            ErrorCode.SHA_MISMATCH,
            f"SHA mismatch. expected={expected_sha256} actual={old_sha}",
        )
    fp.parent.mkdir(parents=True, exist_ok=True)
    fp.write_bytes(data)
    return {
        "path": rel_path,
        "old_sha256": old_sha,
        "new_sha256": sha256_bytes(data),
        "bytes_written": len(data),
    }


def delete_file(
    workspace_root: Path,
    rel_path: str,
    expected_sha256: str | None,
    missing_ok: bool,
    write_allowlist: tuple[str, ...],
) -> dict:
    fp = resolve_in_workspace(workspace_root, rel_path)
    ensure_write_allowed(rel_path, write_allowlist)
    if not fp.exists():
        if missing_ok:
            return {"path": rel_path, "deleted": False}
        raise FilesystemError(ErrorCode.NOT_FOUND, "File not found.")
    if not fp.is_file():
        raise FilesystemError(ErrorCode.VALIDATION_ERROR, "Path is not a file.")
    actual = sha256_file(fp)
    if expected_sha256 is not None and expected_sha256 != actual:
        raise FilesystemError(
            ErrorCode.SHA_MISMATCH,
            f"SHA mismatch. expected={expected_sha256} actual={actual}",
        )
    fp.unlink()
    return {"path": rel_path, "deleted": True, "old_sha256": actual}


def delete_dir(
    workspace_root: Path,
    rel_path: str,
    recursive: bool,
    missing_ok: bool,
    write_allowlist: tuple[str, ...],
) -> dict:
    if is_workspace_root(rel_path):
        raise FilesystemError(
            ErrorCode.VALIDATION_ERROR, "Refusing to delete workspace root."
        )
    fp = resolve_in_workspace(workspace_root, rel_path)
    ensure_write_allowed(rel_path, write_allowlist)
    if not fp.exists():
        if missing_ok:
            return {"path": rel_path, "deleted": False}
        raise FilesystemError(ErrorCode.NOT_FOUND, "Directory not found.")
    if not fp.is_dir():
        raise FilesystemError(ErrorCode.VALIDATION_ERROR, "Path is not a directory.")
    if recursive:
        _validate_tree(workspace_root, fp)
        shutil.rmtree(fp)
    else:
        fp.rmdir()
    return {"path": rel_path, "deleted": True}


def move_path(
    workspace_root: Path,
    src: str,
    dst: str,
    overwrite: bool,
    write_allowlist: tuple[str, ...],
    create_allowlist: tuple[str, ...],
) -> dict:
    src_fp = resolve_in_workspace(workspace_root, src)
    dst_fp = resolve_in_workspace(workspace_root, dst)
    ensure_write_allowed(src, write_allowlist)
    if not src_fp.exists():
        raise FilesystemError(ErrorCode.NOT_FOUND, "Source not found.")
    if dst_fp.exists() and not overwrite:
        raise FilesystemError(ErrorCode.VALIDATION_ERROR, "Destination exists.")
    if dst_fp.exists():
        ensure_write_allowed(dst, write_allowlist)
    else:
        ensure_create_allowed(dst, create_allowlist)
        ensure_write_allowed(dst, write_allowlist)
    dst_fp.parent.mkdir(parents=True, exist_ok=True)
    if src_fp.is_dir():
        _validate_tree(workspace_root, src_fp)
    shutil.move(str(src_fp), str(dst_fp))
    return {"src": src, "dst": dst}


def copy_path(
    workspace_root: Path,
    src: str,
    dst: str,
    overwrite: bool,
    write_allowlist: tuple[str, ...],
    create_allowlist: tuple[str, ...],
) -> dict:
    src_fp = resolve_in_workspace(workspace_root, src)
    dst_fp = resolve_in_workspace(workspace_root, dst)
    if not src_fp.exists():
        raise FilesystemError(ErrorCode.NOT_FOUND, "Source not found.")
    if dst_fp.exists() and not overwrite:
        raise FilesystemError(ErrorCode.VALIDATION_ERROR, "Destination exists.")
    if dst_fp.exists():
        ensure_write_allowed(dst, write_allowlist)
    else:
        ensure_create_allowed(dst, create_allowlist)
        ensure_write_allowed(dst, write_allowlist)
    dst_fp.parent.mkdir(parents=True, exist_ok=True)
    if src_fp.is_dir():
        _validate_tree(workspace_root, src_fp)
        if dst_fp.exists():
            shutil.rmtree(dst_fp)
        shutil.copytree(src_fp, dst_fp)
        return {"src": src, "dst": dst, "type": "dir"}
    if not src_fp.is_file():
        raise FilesystemError(
            ErrorCode.VALIDATION_ERROR, "Source is not a file or directory."
        )
    shutil.copy2(src_fp, dst_fp)
    return {"src": src, "dst": dst, "type": "file"}
