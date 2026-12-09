"""Hard-coded denylist for sensitive paths (.git, .env, *.key, ...).

Matches any path segment, not only the root segment, so a deeply nested
.git or secrets/ subtree is still rejected.
"""
from __future__ import annotations

from shared.paths import norm_rel

DENY_PREFIXES: tuple[str, ...] = (
    ".git/",
    ".github/",
    ".env",
    ".env.",
    "vendor/",
    "node_modules/",
    "storage/",
    "secrets/",
)

DENY_GLOBS: tuple[str, ...] = (
    "*.key",
    "*.pem",
    "*.p12",
    "*.kdbx",
)


def is_denied(rel_path: str) -> bool:
    rel = norm_rel(rel_path).lower()
    if not rel:
        return False
    segments = rel.split("/")

    for raw in DENY_PREFIXES:
        prefix = raw.lower()
        if prefix.endswith("/"):
            target = prefix[:-1]
            if target in segments:
                return True
        else:
            for seg in segments:
                if seg == prefix or seg.startswith(prefix):
                    return True

    basename = segments[-1]
    for g in DENY_GLOBS:
        if g.startswith("*.") and basename.endswith(g[1:].lower()):
            return True

    return False

# Denylist configurable por entorno: se suma a la fija, nunca la sustituye.
import os as _os
DENY_PREFIXES = DENY_PREFIXES + tuple(
    p.strip() for p in _os.getenv("DENY_LIST", "").split(",") if p.strip()
)
