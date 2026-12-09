"""Each handler returns the standard envelope on success and on error."""
from __future__ import annotations

from pathlib import Path

from core.config import Settings
from features.list_dir.handler import handle as list_dir_handle
from features.info.handler import handle as info_handle


def _settings(root: Path) -> Settings:
    return Settings(workspace_root=root, write_allowlist=("tests",),
                    create_allowlist=("tests",))


def test_list_dir_handler_success(tmp_path: Path):
    (tmp_path / "a").mkdir()
    r = list_dir_handle(_settings(tmp_path), ".")
    assert r["ok"] is True
    assert "entries" in r["data"]
    assert "duration_ms" in r["meta"]


def test_list_dir_handler_escape(tmp_path: Path):
    r = list_dir_handle(_settings(tmp_path), "../..")
    assert r["ok"] is False
    assert r["error"]["code"] == "PATH_OUTSIDE_ROOT"


def test_info_handler_returns_envelope(tmp_path: Path):
    r = info_handle(_settings(tmp_path))
    assert r["ok"] is True
    assert r["data"]["workspace_root"] == str(tmp_path)
    assert r["data"]["write_allowlist"] == ["tests"]
