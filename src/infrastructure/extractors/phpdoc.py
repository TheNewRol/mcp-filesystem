"""PHPDoc extractor (regex-based, lightweight)."""
from __future__ import annotations

import re
from pathlib import Path

from infrastructure.extractors.base import DocExtractorStrategy, SymbolDoc
from infrastructure.extractors.jsdoc import PARAM_RX, _clean_block, _split_params

PHPDOC_RX = re.compile(r"/\*\*(.*?)\*/\s*function\s+([A-Za-z_]\w*)\s*\((.*?)\)", re.S)


class PHPDocStrategy(DocExtractorStrategy):
    language = "phpdoc"
    extensions = (".php",)

    def extract(self, code_root: Path, path: Path, text: str) -> list[SymbolDoc]:
        out: list[SymbolDoc] = []
        for m in PHPDOC_RX.finditer(text):
            block, fn_name, signature = m.groups()
            params = PARAM_RX.findall(block) or _split_params(signature)
            out.append(
                SymbolDoc(
                    language=self.language,
                    file=str(path.relative_to(code_root)),
                    symbol=fn_name,
                    signature=signature.strip(),
                    params=params,
                    doc=_clean_block(block),
                )
            )
        return out
