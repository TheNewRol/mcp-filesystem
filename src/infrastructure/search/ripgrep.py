"""Ripgrep-backed search strategy."""
from __future__ import annotations

import json
import shutil
import subprocess
from dataclasses import asdict
from pathlib import Path

from core.errors import ErrorCode, FilesystemError
from infrastructure.search.base import (
    SearchHit,
    SearchRequest,
    SearchStrategy,
)
from shared.denylist import DENY_GLOBS, DENY_PREFIXES, is_denied
from shared.paths import resolve_in_workspace, to_workspace_rel


def _case_flags(case_mode: str) -> list[str]:
    if case_mode == "insensitive":
        return ["-i"]
    if case_mode == "sensitive":
        return ["-s"]
    return ["-S"]


def _deny_globs() -> list[str]:
    out: list[str] = []
    for prefix in DENY_PREFIXES:
        if prefix.endswith("/"):
            out.append(f"!{prefix}**")
        else:
            out.append(f"!{prefix}")
            out.append(f"!{prefix}*")
    for g in DENY_GLOBS:
        out.append(f"!{g}")
    return out


class RipgrepStrategy(SearchStrategy):
    name = "ripgrep"

    def is_available(self) -> bool:
        return shutil.which("rg") is not None

    def search(self, req: SearchRequest) -> dict:
        abs_bases: list[Path] = []
        for rel_base in req.paths:
            base = resolve_in_workspace(req.workspace_root, rel_base)
            if base.exists():
                abs_bases.append(base)
        if not abs_bases:
            return {"hits": [], "truncated": False, "backend": self.name}

        cmd: list[str] = [
            "rg",
            "--json",
            "--no-heading",
            "--line-number",
            *_case_flags(req.case_mode),
            f"--max-count={req.max_hits}",
            "--max-columns=300",
            "--max-columns-preview",
            f"--max-filesize={req.max_file_bytes}",
            "--text",
        ]
        if not req.is_regex:
            cmd += ["-F"]
        for g in req.globs or []:
            cmd += ["--glob", g]
        for g in _deny_globs():
            cmd += ["--glob", g]
        cmd += [req.pattern]
        cmd += [str(p) for p in abs_bases]

        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=False,
                timeout=req.rg_timeout_s,
            )
        except subprocess.TimeoutExpired as e:
            raise FilesystemError(ErrorCode.IO_ERROR, f"ripgrep timeout after {req.rg_timeout_s}s") from e

        if proc.returncode == 2:
            msg = proc.stderr.strip() or "ripgrep error"
            raise FilesystemError(ErrorCode.VALIDATION_ERROR, msg)

        hits: list[SearchHit] = []
        for line in proc.stdout.splitlines():
            try:
                evt = json.loads(line)
            except json.JSONDecodeError:
                continue
            if evt.get("type") != "match":
                continue
            data = evt.get("data", {})
            path_text = (data.get("path") or {}).get("text")
            if not path_text:
                continue
            try:
                rel = to_workspace_rel(req.workspace_root, Path(path_text).resolve())
            except Exception:
                continue
            if is_denied(rel):
                continue
            ln = int(data.get("line_number") or 0)
            sub = data.get("submatches") or []
            if not sub:
                continue
            col = int(sub[0].get("start", 0)) + 1
            snippet = ((data.get("lines") or {}).get("text") or "").rstrip("\n")[:300]
            hits.append(SearchHit(path=rel, line=ln, col=col, snippet=snippet))
            if len(hits) >= req.max_hits:
                return {
                    "hits": [asdict(h) for h in hits],
                    "truncated": True,
                    "backend": self.name,
                }
        return {
            "hits": [asdict(h) for h in hits],
            "truncated": False,
            "backend": self.name,
        }
