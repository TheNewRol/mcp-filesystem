from __future__ import annotations
from dataclasses import dataclass

from infrastructure.images.reader import DEFAULT_DIMENSION


@dataclass
class ReadImageRequest:
    path: str
    max_dimension: int = DEFAULT_DIMENSION
