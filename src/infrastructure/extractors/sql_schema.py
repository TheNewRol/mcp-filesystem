"""SQL schema extractor + Mermaid ER renderer."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from infrastructure.extractors.base import DocExtractorStrategy, SymbolDoc

CREATE_TABLE_RX = re.compile(r"create\s+table\s+([A-Za-z_][\w]*)\s*\((.*?)\);", re.I | re.S)


@dataclass
class TableSchema:
    name: str
    columns: list[str]


@dataclass
class SQLSchemaStrategy(DocExtractorStrategy):
    language: str = "sql-schema"
    extensions: tuple[str, ...] = (".sql",)
    tables: list[TableSchema] = field(default_factory=list)

    def reset(self) -> None:
        self.tables = []

    def extract(self, code_root: Path, path: Path, text: str) -> list[SymbolDoc]:
        for match in CREATE_TABLE_RX.finditer(text):
            table_name, cols_block = match.groups()
            columns: list[str] = []
            for raw in cols_block.split(","):
                line = raw.strip()
                if not line or line.lower().startswith(("primary key", "foreign key", "constraint")):
                    continue
                col_name = line.split()[0].strip("`\"")
                columns.append(col_name)
            self.tables.append(TableSchema(name=table_name, columns=columns))
        return []


def to_mermaid_er(tables: list[TableSchema]) -> str:
    lines = ["erDiagram"]
    for table in tables:
        lines.append(f"  {table.name} {{")
        for col in table.columns:
            lines.append(f"    string {col}")
        lines.append("  }")
    return "\n".join(lines)
