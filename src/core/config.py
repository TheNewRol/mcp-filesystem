"""Immutable Settings loaded once at process start."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _csv_env(name: str, default: str) -> tuple[str, ...]:
    raw = os.getenv(name, default)
    parts = [p.strip() for p in raw.split(",") if p.strip()]
    return tuple(parts)


@dataclass(frozen=True)
class Settings:
    workspace_root: Path
    read_max_bytes: int = 262_144
    # files_read_image: tope del fichero de entrada y del contenido devuelto.
    image_max_bytes: int = 20_971_520
    image_max_output_bytes: int = 3_750_000
    search_max_hits: int = 20
    search_max_file_bytes: int = 1_048_576
    write_max_bytes: int = 1_048_576
    list_max_entries: int = 50
    rg_timeout_s: float = 8.0
    write_allowlist: tuple[str, ...] = ()
    create_allowlist: tuple[str, ...] = ()
    log_level: str = "ERROR"
    # Transporte MCP (stdio por defecto; http/https opt-in vía constante de
    # contenedor MCP_TRANSPORT — ver docstring de load() y main.py:run()).
    mcp_transport: str = "stdio"
    mcp_host: str = "0.0.0.0"
    mcp_port: int = 8000
    mcp_ssl_certfile: str | None = None
    mcp_ssl_keyfile: str | None = None
    # OAuth 2.1 resource-server settings (Casdoor como Authorization Server).
    # Si oauth_issuer_url no esta definido, la autenticacion queda deshabilitada
    # (comportamiento identico al de antes de anadir soporte OAuth).
    oauth_issuer_url: str | None = None
    oauth_introspection_endpoint: str | None = None
    oauth_client_id: str | None = None
    oauth_client_secret: str | None = None
    oauth_resource_server_url: str | None = None
    oauth_required_scopes: tuple[str, ...] = ()

    @staticmethod
    def load() -> "Settings":
        root = Path(os.getenv("WORKSPACE_ROOT", "/code")).resolve()

        # MCP_TRANSPORT es la "constante de contenedor" (ENV en Dockerfile o
        # `docker run -e`) que decide cómo se sirve este proceso:
        #   stdio  (default) : Claude Desktop vía `docker run -i`, sin red.
        #   http             : streamable-http en claro, para detrás de un
        #                      reverse proxy que termine TLS (nginx/traefik).
        #   https            : streamable-http con TLS terminado aquí mismo
        #                      (requiere MCP_SSL_CERTFILE + MCP_SSL_KEYFILE).
        mcp_transport = os.getenv("MCP_TRANSPORT", "stdio").strip().lower()
        if mcp_transport not in {"stdio", "http", "https"}:
            raise ValueError(
                f"MCP_TRANSPORT debe ser 'stdio', 'http' o 'https'; recibido: {mcp_transport!r}"
            )
        mcp_ssl_certfile = os.getenv("MCP_SSL_CERTFILE") or None
        mcp_ssl_keyfile = os.getenv("MCP_SSL_KEYFILE") or None
        if mcp_transport == "https" and not (mcp_ssl_certfile and mcp_ssl_keyfile):
            raise ValueError(
                "MCP_TRANSPORT=https requiere MCP_SSL_CERTFILE y MCP_SSL_KEYFILE"
            )

        oauth_issuer_url = os.getenv("OAUTH_ISSUER_URL") or None
        oauth_introspection_endpoint = os.getenv("OAUTH_INTROSPECTION_ENDPOINT") or None
        oauth_client_id = os.getenv("OAUTH_CLIENT_ID") or None
        oauth_client_secret = os.getenv("OAUTH_CLIENT_SECRET") or None
        oauth_resource_server_url = os.getenv("OAUTH_RESOURCE_SERVER_URL") or None
        oauth_required_scopes = _csv_env("OAUTH_REQUIRED_SCOPES", "")

        return Settings(
            workspace_root=root,
            read_max_bytes=int(os.getenv("READ_MAX_BYTES", "262144")),
            image_max_bytes=int(os.getenv("IMAGE_MAX_BYTES", "20971520")),
            image_max_output_bytes=int(os.getenv("IMAGE_MAX_OUTPUT_BYTES", "3750000")),
            search_max_hits=int(os.getenv("SEARCH_MAX_HITS", "20")),
            search_max_file_bytes=int(os.getenv("SEARCH_MAX_FILE_BYTES", "1048576")),
            write_max_bytes=int(os.getenv("WRITE_MAX_BYTES", "1048576")),
            list_max_entries=int(os.getenv("LIST_MAX_ENTRIES", "50")),
            rg_timeout_s=float(os.getenv("RG_TIMEOUT_S", "8")),
            write_allowlist=_csv_env("WRITE_ALLOWLIST", "tests"),
            create_allowlist=_csv_env("CREATE_ALLOWLIST", "tests"),
            log_level=os.getenv("MCP_LOG_LEVEL", "ERROR"),
            mcp_transport=mcp_transport,
            mcp_host=os.getenv("MCP_HOST", "0.0.0.0"),
            mcp_port=int(os.getenv("MCP_PORT", "8000")),
            mcp_ssl_certfile=mcp_ssl_certfile,
            mcp_ssl_keyfile=mcp_ssl_keyfile,
            oauth_issuer_url=oauth_issuer_url,
            oauth_introspection_endpoint=oauth_introspection_endpoint,
            oauth_client_id=oauth_client_id,
            oauth_client_secret=oauth_client_secret,
            oauth_resource_server_url=oauth_resource_server_url,
            oauth_required_scopes=oauth_required_scopes,
        )
