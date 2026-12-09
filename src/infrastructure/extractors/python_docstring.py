"""Python AST-based docstring extractor."""
from __future__ import annotations

import ast
from pathlib import Path

from infrastructure.extractors.base import DocExtractorStrategy, SymbolDoc


class PythonDocstringStrategy(DocExtractorStrategy):
    language = "python-docstring"
    extensions = (".py",)

    def extract(self, code_root: Path, path: Path, text: str) -> list[SymbolDoc]:
        try:
            tree = ast.parse(text)
        except SyntaxError:
            return []
        out: list[SymbolDoc] = []
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                continue
            doc = ast.get_docstring(node) or ""
            if not doc:
                continue
            if isinstance(node, ast.ClassDef):
                params: list[str] = []
                signature = ""
            else:
                params = [a.arg for a in node.args.args if a.arg != "self"]
                signature = ", ".join(params)
            out.append(
                SymbolDoc(
                    language=self.language,
                    file=str(path.relative_to(code_root)),
                    symbol=node.name,
                    signature=signature,
                    params=params,
                    doc=doc.strip(),
                )
            )
        return out
