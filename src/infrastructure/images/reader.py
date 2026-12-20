"""Read an image under WORKSPACE_ROOT and prepare it for MCP image content.

Only PNG, JPEG and WebP are accepted, detected by content (Pillow), not by
extension. The long edge is reduced to ``max_dimension`` and the encoded
result is kept under ``max_output_bytes`` by shrinking it further if needed.
"""
from __future__ import annotations

import io
from dataclasses import dataclass
from pathlib import Path

from PIL import Image as PILImage
from PIL import ImageOps

from core.errors import ErrorCode, FilesystemError
from infrastructure.fs.reader import resolve_in_workspace

SUPPORTED_FORMATS: dict[str, str] = {"PNG": "png", "JPEG": "jpeg", "WEBP": "webp"}
MIN_DIMENSION = 32
MAX_DIMENSION = 2000
DEFAULT_DIMENSION = 1568
_SHRINK_STEP = 0.75


@dataclass(frozen=True)
class PreparedImage:
    data: bytes
    format: str  # png | jpeg | webp
    width: int
    height: int
    original_width: int
    original_height: int
    original_size: int

    @property
    def resized(self) -> bool:
        return (self.width, self.height) != (self.original_width, self.original_height)


def _encode(img: PILImage.Image, fmt: str) -> bytes:
    buf = io.BytesIO()
    if fmt == "jpeg":
        if img.mode not in ("RGB", "L"):
            img = img.convert("RGB")
        img.save(buf, format="JPEG", quality=85, optimize=True)
    elif fmt == "webp":
        img.save(buf, format="WEBP", quality=85)
    else:
        img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def read_image(workspace_root: Path, rel_path: str, max_dimension: int,
               max_input_bytes: int, max_output_bytes: int) -> PreparedImage:
    if not MIN_DIMENSION <= int(max_dimension) <= MAX_DIMENSION:
        raise FilesystemError(
            ErrorCode.VALIDATION_ERROR,
            f"max_dimension must be between {MIN_DIMENSION} and {MAX_DIMENSION}.",
        )
    p = resolve_in_workspace(workspace_root, rel_path)
    if not p.exists() or not p.is_file():
        raise FilesystemError(ErrorCode.NOT_FOUND, f"File not found: {rel_path}")
    size = p.stat().st_size
    if size > max_input_bytes:
        raise FilesystemError(
            ErrorCode.LIMIT_EXCEEDED,
            f"Image is {size} bytes; IMAGE_MAX_BYTES is {max_input_bytes}.",
        )
    raw = p.read_bytes()
    try:
        img = PILImage.open(io.BytesIO(raw))
        pil_format = img.format or ""
        if pil_format not in SUPPORTED_FORMATS:
            raise FilesystemError(
                ErrorCode.VALIDATION_ERROR,
                f"Unsupported image format {pil_format or 'unknown'}; use PNG, JPEG or WebP.",
            )
        img.load()
    except FilesystemError:
        raise
    except PILImage.DecompressionBombError as exc:
        raise FilesystemError(ErrorCode.LIMIT_EXCEEDED, str(exc)) from exc
    except Exception as exc:  # Pillow raises several types for broken files
        raise FilesystemError(ErrorCode.VALIDATION_ERROR,
                              f"Not a readable image: {exc}") from exc

    fmt = SUPPORTED_FORMATS[pil_format]
    rotated = img.getexif().get(0x0112, 1) not in (0, 1)  # EXIF Orientation
    img = ImageOps.exif_transpose(img)
    ow, oh = img.size
    limit = int(max_dimension)

    # Untouched original: no resize needed, no EXIF rotation, small enough.
    if max(ow, oh) <= limit and len(raw) <= max_output_bytes and not rotated:
        return PreparedImage(raw, fmt, ow, oh, ow, oh, size)

    while True:
        scale = min(1.0, limit / max(ow, oh))
        w, h = max(1, round(ow * scale)), max(1, round(oh * scale))
        out = img if (w, h) == (ow, oh) else img.resize((w, h), PILImage.LANCZOS)
        data = _encode(out, fmt)
        if len(data) <= max_output_bytes:
            return PreparedImage(data, fmt, w, h, ow, oh, size)
        if fmt == "png" and img.mode in ("RGB", "L"):
            fmt = "jpeg"  # no transparency to keep: JPEG is far smaller
            continue
        new_limit = int(min(limit, max(ow, oh)) * _SHRINK_STEP)
        if new_limit < MIN_DIMENSION:
            raise FilesystemError(
                ErrorCode.LIMIT_EXCEEDED,
                f"Cannot fit image under IMAGE_MAX_OUTPUT_BYTES ({max_output_bytes}).",
            )
        limit = new_limit
