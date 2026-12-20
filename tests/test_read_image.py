"""files_read_image: formats, resize, limits and path checks."""
from __future__ import annotations

import asyncio
import io
import json
from pathlib import Path

import pytest
from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.exceptions import ToolError
from mcp.server.fastmcp.utilities.types import Image
from PIL import Image as PILImage

from core.config import Settings
from features.read_image.handler import handle


def _settings(root: Path, **kw) -> Settings:
    return Settings(workspace_root=root, **kw)


def _write(root: Path, name: str, size=(48, 32), fmt="PNG", mode="RGB", **save) -> Path:
    p = root / name
    p.parent.mkdir(parents=True, exist_ok=True)
    PILImage.new(mode, size, (200, 30, 30) if mode == "RGB" else (200, 30, 30, 128)).save(p, format=fmt, **save)
    return p


def _decode(result: list) -> tuple[PILImage.Image, dict, Image]:
    img, meta = result
    assert isinstance(img, Image)
    return PILImage.open(io.BytesIO(img.data)), json.loads(meta), img


@pytest.mark.parametrize("name,fmt,mime", [
    ("a.png", "PNG", "image/png"),
    ("a.jpg", "JPEG", "image/jpeg"),
    ("a.webp", "WEBP", "image/webp"),
])
def test_small_image_returned_untouched(tmp_path: Path, name, fmt, mime):
    p = _write(tmp_path, name, fmt=fmt)
    out, meta, img = _decode(handle(_settings(tmp_path), name, 1568))
    assert img.data == p.read_bytes()
    assert img.to_image_content().mimeType == mime
    assert out.size == (48, 32)
    assert meta["resized"] is False


def test_format_detected_by_content_not_extension(tmp_path: Path):
    _write(tmp_path, "photo.png", fmt="JPEG")
    _, meta, img = _decode(handle(_settings(tmp_path), "photo.png", 1568))
    assert meta["format"] == "jpeg"
    assert img.to_image_content().mimeType == "image/jpeg"


def test_long_edge_reduced(tmp_path: Path):
    _write(tmp_path, "big.png", size=(800, 400))
    out, meta, _ = _decode(handle(_settings(tmp_path), "big.png", 200))
    assert out.size == (200, 100)
    assert (meta["original_width"], meta["original_height"]) == (800, 400)
    assert meta["resized"] is True


def test_transparency_kept_in_png(tmp_path: Path):
    _write(tmp_path, "alpha.png", size=(400, 400), mode="RGBA")
    out, meta, _ = _decode(handle(_settings(tmp_path), "alpha.png", 100))
    assert meta["format"] == "png"
    assert out.mode == "RGBA"


def test_output_cap_shrinks_further(tmp_path: Path):
    p = tmp_path / "noise.png"
    PILImage.effect_noise((600, 600), 100).convert("RGB").save(p)
    out, meta, img = _decode(handle(_settings(tmp_path, image_max_output_bytes=20_000), "noise.png", 600))
    assert len(img.data) <= 20_000
    assert meta["returned_size"] == len(img.data)


def test_exif_rotation_applied(tmp_path: Path):
    p = tmp_path / "rot.jpg"
    im = PILImage.new("RGB", (60, 20), (10, 10, 10))
    exif = im.getexif()
    exif[0x0112] = 6  # rotate 90° CW on display
    im.save(p, format="JPEG", exif=exif)
    out, meta, _ = _decode(handle(_settings(tmp_path), "rot.jpg", 1568))
    assert out.size == (20, 60)


@pytest.mark.parametrize("path,code", [
    ("../outside.png", "PATH_OUTSIDE_ROOT"),
    (".git/x.png", "PATH_DENIED"),
    ("missing.png", "NOT_FOUND"),
])
def test_path_errors(tmp_path: Path, path, code):
    with pytest.raises(ToolError, match=f"^{code}:"):
        handle(_settings(tmp_path), path, 1568)


def test_unsupported_format(tmp_path: Path):
    PILImage.new("P", (10, 10)).save(tmp_path / "a.gif")
    with pytest.raises(ToolError, match="^VALIDATION_ERROR: Unsupported image format GIF"):
        handle(_settings(tmp_path), "a.gif", 1568)


def test_not_an_image(tmp_path: Path):
    (tmp_path / "fake.png").write_text("hola")
    with pytest.raises(ToolError, match="^VALIDATION_ERROR:"):
        handle(_settings(tmp_path), "fake.png", 1568)


def test_input_size_cap(tmp_path: Path):
    _write(tmp_path, "a.png")
    with pytest.raises(ToolError, match="^LIMIT_EXCEEDED:"):
        handle(_settings(tmp_path, image_max_bytes=10), "a.png", 1568)


@pytest.mark.parametrize("dim", [0, 31, 2001])
def test_max_dimension_bounds(tmp_path: Path, dim):
    _write(tmp_path, "a.png")
    with pytest.raises(ToolError, match="^VALIDATION_ERROR: max_dimension"):
        handle(_settings(tmp_path), "a.png", dim)


def test_tool_returns_image_content_over_mcp(tmp_path: Path):
    """Through FastMCP, the client gets ImageContent + TextContent, not JSON base64."""
    _write(tmp_path, "a.png")
    settings = _settings(tmp_path)
    mcp = FastMCP("t")

    @mcp.tool(structured_output=False)
    def files_read_image(path: str, max_dimension: int = 1568) -> list:
        return handle(settings, path, max_dimension)

    content = asyncio.run(mcp.call_tool("files_read_image", {"path": "a.png"}))
    blocks = content[0] if isinstance(content, tuple) else content
    assert [b.type for b in blocks] == ["image", "text"]
    assert blocks[0].mimeType == "image/png"
