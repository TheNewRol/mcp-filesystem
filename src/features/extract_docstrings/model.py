from __future__ import annotations
from dataclasses import dataclass


@dataclass
class ExtractDocstringsRequest:
    paths: list[str]
    language: str = "all"  # all | python | js | php
