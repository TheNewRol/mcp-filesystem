from __future__ import annotations
from core.config import Settings
from features.read_image.model import ReadImageRequest
from infrastructure.images.reader import PreparedImage, read_image


def execute(settings: Settings, req: ReadImageRequest) -> PreparedImage:
    return read_image(settings.workspace_root, req.path, req.max_dimension,
                      settings.image_max_bytes, settings.image_max_output_bytes)
