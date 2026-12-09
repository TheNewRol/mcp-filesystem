from __future__ import annotations
from dataclasses import dataclass


@dataclass
class ExtractSqlSchemaRequest:
    paths: list[str]
    include_mermaid: bool = True
