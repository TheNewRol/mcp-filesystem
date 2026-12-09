"""Stat, raw byte reads, line-based reads, base64 reads, snapshot."""
from __future__ import annotations

import base64
from pathlib import Path

from shared.hashing import sha256_file
from shared.limits import clamp_length, clamp_offset
from core.errors import ErrorCode, FilesystemError
from shared.denylist import is_denied
from shared.paths import resolve_in_workspace as _resolve_in_workspace


def resolve_in_workspace(workspace_root: Path, rel_path: str) -> Path:
    """Resolve and refuse reads of denied paths (DENY_PREFIXES + DENY_LIST)."""
    if is_denied(rel_path):
        raise FilesystemError(ErrorCode.PATH_DENIED, "Path is denied.")
    return _resolve_in_workspace(workspace_root, rel_path)


def stat_file(workspace_root: Path, rel_path: str) -> dict:
    p = resolve_in_workspace(workspace_root, rel_path)
    if not p.exists() or not p.is_file():
        return {"exists": False, "path": rel_path}
    return {
        "exists": True,
        "type": "file",
        "path": rel_path,
        "size": p.stat().st_size,
        "sha256": sha256_file(p),
    }


def read_raw(
    workspace_root: Path,
    rel_path: str,
    offset: int,
    length: int | None,
    compute_sha256: bool,
    read_max_bytes: int,
) -> dict:
    p = resolve_in_workspace(workspace_root, rel_path)
    if not p.exists() or not p.is_file():
        return {"path": rel_path, "exists": False}
    size = p.stat().st_size
    o = clamp_offset(offset)
    n = (
        min(read_max_bytes, max(0, size - o))
        if length is None
        else clamp_length(length, read_max_bytes)
    )
    with p.open("rb") as f:
        f.seek(o)
        chunk = f.read(n)
    return {
        "path": rel_path,
        "exists": True,
        "offset": o,
        "length": len(chunk),
        "size": size,
        "sha256": sha256_file(p) if compute_sha256 else None,
        "text": chunk.decode("utf-8", errors="replace"),
        "truncated": (o + len(chunk)) < size,
    }


def read_lines(
    workspace_root: Path,
    rel_path: str,
    start_line: int,
    line_count: int,
    include_line_numbers: bool,
    compute_sha256: bool,
    read_max_bytes: int,
) -> dict:
    p = resolve_in_workspace(workspace_root, rel_path)
    if not p.exists() or not p.is_file():
        return {"path": rel_path, "exists": False}
    start_line = max(1, int(start_line))
    line_count = max(0, int(line_count))
    out: list[object] = []
    bytes_out = 0
    truncated = False
    with p.open("r", encoding="utf-8", errors="replace") as f:
        for ln, raw_line in enumerate(f, start=1):
            if ln < start_line:
                continue
            if len(out) >= line_count:
                truncated = True
                break
            line = raw_line.rstrip("\n")
            if line.endswith("\r"):
                line = line[:-1]
            out.append({"line": ln, "text": line} if include_line_numbers else line)
            bytes_out += len(line.encode("utf-8", errors="replace"))
            if bytes_out >= read_max_bytes:
                truncated = True
                break
    end_line = (start_line + len(out) - 1) if out else (start_line - 1)
    return {
        "path": rel_path,
        "exists": True,
        "start_line": start_line,
        "requested": line_count,
        "returned": len(out),
        "end_line": end_line,
        "sha256": sha256_file(p) if compute_sha256 else None,
        "lines": out,
        "truncated": truncated,
    }


def read_bytes_b64(
    workspace_root: Path,
    rel_path: str,
    offset: int,
    length: int | None,
    compute_sha256: bool,
    read_max_bytes: int,
) -> dict:
    p = resolve_in_workspace(workspace_root, rel_path)
    if not p.exists() or not p.is_file():
        return {"path": rel_path, "exists": False}
    size = p.stat().st_size
    o = clamp_offset(offset)
    n = (
        min(read_max_bytes, max(0, size - o))
        if length is None
        else clamp_length(length, read_max_bytes)
    )
    with p.open("rb") as f:
        f.seek(o)
        chunk = f.read(n)
    return {
        "path": rel_path,
        "exists": True,
        "offset": o,
        "length": len(chunk),
        "size": size,
        "sha256": sha256_file(p) if compute_sha256 else None,
        "data_base64": base64.b64encode(chunk).decode("ascii"),
        "truncated": (o + len(chunk)) < size,
    }


def snapshot(
    workspace_root: Path,
    paths: list[str],
    compute_sha256: bool,
) -> dict:
    out: list[dict] = []
    for rel in paths:
        p = resolve_in_workspace(workspace_root, rel)
        if not p.exists():
            out.append({"path": rel, "exists": False})
            continue
        if p.is_dir():
            out.append({"path": rel, "exists": True, "type": "dir"})
            continue
        if p.is_file():
            item = {"path": rel, "exists": True, "type": "file", "size": p.stat().st_size}
            if compute_sha256:
                item["sha256"] = sha256_file(p)
            out.append(item)
            continue
        out.append({"path": rel, "exists": True, "type": "other"})
    return {"items": out}
