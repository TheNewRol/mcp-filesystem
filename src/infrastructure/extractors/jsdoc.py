"""JSDoc / TSDoc extractor (regex-based, lightweight)."""
from __future__ import annotations

import re
from pathlib import Path

from infrastructure.extractors.base import DocExtractorStrategy, SymbolDoc

JSDOC_RX = re.compile(
    r"/\*\*(.*?)\*/\s*(?:export\s+)?(?:async\s+)?function\s+([A-Za-z_]\w*)\s*\((.*?)\)",
    re.S,
)
PARAM_RX = re.compile(r"@param\s+[^\s]+\s+\$?([A-Za-z_]\w*)")


def _clean_block(text: str) -> str:
    lines = []
    for line in text.splitlines():
        line = re.sub(r"^\s*\* ?", "", line)
        lines.append(line.rstrip())
    return "\n".join(lines).strip()


def _split_params(signature: str) -> list[str]:
    out: list[str] = []
    for part in signature.split(","):
        token = part.strip()
        if not token:
            continue
        token = token.split("=")[0].strip()
        token = token.split(":")[0].strip()
        token = token.lstrip("$")
        name = token.split()[-1] if " " in token else token
        if name:
            out.append(name)
    return out


class JSDocStrategy(DocExtractorStrategy):
    language = "jsdoc"
    extensions = (".js", ".ts")

    def extract(self, code_root: Path, path: Path, text: str) -> list[SymbolDoc]:
        out: list[SymbolDoc] = []
        for m in JSDOC_RX.finditer(text):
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
