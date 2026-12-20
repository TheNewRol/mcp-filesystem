"""MCP server entrypoint.

Thin registration layer: each MCP tool is wired to a feature handler.
All business logic lives in features/*/use_case.py.
"""
from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from core.config import Settings
from core.logging import configure as configure_logging
from infrastructure.caching import Cache
from features.apply_patch import handler as apply_patch_handler
from features.copy_path import handler as copy_path_handler
from features.delete_dir import handler as delete_dir_handler
from features.delete_file import handler as delete_file_handler
from features.find_files import handler as find_files_handler
from features.glob_multi import handler as glob_multi_handler
from features.info import handler as info_handler
from features.list_dir import handler as list_dir_handler
from features.mkdir_dir import handler as mkdir_dir_handler
from features.move_path import handler as move_path_handler
from features.read_bytes_base64 import handler as read_bytes_handler
from features.read_image import handler as read_image_handler
from features.read_lines import handler as read_lines_handler
from features.read_raw import handler as read_raw_handler
from features.search_in_file import handler as search_in_file_handler
from features.search_workspace import handler as search_workspace_handler
from features.snapshot import handler as snapshot_handler
from features.stat_file import handler as stat_file_handler
from features.write_bytes_base64 import handler as write_bytes_handler
from features.write_text import handler as write_text_handler
from features.append_text import handler as append_text_handler
from features.replace_text import handler as replace_text_handler
from features.extract_docstrings import handler as extract_docstrings_handler
from features.extract_sql_schema import handler as extract_sql_schema_handler
from features.generate_code import handler as generate_code_handler
from features.list_tools import handler as list_tools_handler


from core.auth import IntrospectionTokenVerifier
from mcp.server.auth.settings import AuthSettings

settings = Settings.load()
configure_logging(settings.log_level)

_fastmcp_auth_kwargs: dict = {}
if settings.oauth_issuer_url and settings.oauth_resource_server_url:
    _fastmcp_auth_kwargs["token_verifier"] = IntrospectionTokenVerifier(
        introspection_endpoint=settings.oauth_introspection_endpoint
        or f"{settings.oauth_issuer_url}/api/login/oauth/introspect",
        client_id=settings.oauth_client_id or "",
        client_secret=settings.oauth_client_secret or "",
        resource_server_url=settings.oauth_resource_server_url,
    )
    _fastmcp_auth_kwargs["auth"] = AuthSettings(
        issuer_url=settings.oauth_issuer_url,
        resource_server_url=settings.oauth_resource_server_url,
        required_scopes=list(settings.oauth_required_scopes) or None,
    )

mcp = FastMCP(
    "mcp-filesystem",
    host=settings.mcp_host,
    port=settings.mcp_port,
    **_fastmcp_auth_kwargs,
)

# Initialize caching infrastructure (can be extended for glob results)
_glob_cache: Cache[dict] = Cache(compute=lambda: {}, ttl_seconds=300)


@mcp.tool()
def files_list_dir(path: str, recursive: bool = False,
                   glob: str | None = None, max_entries: int | None = None) -> dict:
    """List directory entries under WORKSPACE_ROOT, optionally recursive/globbed."""
    return list_dir_handler.handle(settings, path, recursive, glob, max_entries)


@mcp.tool()
def files_find(paths: list[str], glob: str, max_hits: int = 200) -> dict:
    """Find paths matching a glob under one or more base directories."""
    return find_files_handler.handle(settings, paths, glob, max_hits)


@mcp.tool()
def files_glob(paths: list[str], globs: list[str], max_hits: int = 20) -> dict:
    """Run multiple globs in batch. Returns hits keyed by glob pattern."""
    return glob_multi_handler.handle(settings, paths, globs, max_hits)


@mcp.tool()
def files_stat(path: str) -> dict:
    """Return existence, size and sha256 for a file under WORKSPACE_ROOT."""
    return stat_file_handler.handle(settings, path)


@mcp.tool()
def files_read_raw(path: str, offset: int = 0, length: int | None = None,
                   compute_sha256: bool = True) -> dict:
    """Read a bounded UTF-8 chunk of a file (offset/length, max READ_MAX_BYTES)."""
    return read_raw_handler.handle(settings, path, offset, length, compute_sha256)


@mcp.tool()
def files_read_lines(path: str, start_line: int = 1, line_count: int = 200,
                     include_line_numbers: bool = False, compute_sha256: bool = True) -> dict:
    """Read a range of lines from a UTF-8 file, bounded by READ_MAX_BYTES."""
    return read_lines_handler.handle(settings, path, start_line, line_count,
                                     include_line_numbers, compute_sha256)


@mcp.tool()
def files_read_bytes_base64(path: str, offset: int = 0, length: int | None = None,
                            compute_sha256: bool = True) -> dict:
    """Read raw bytes from a file as base64, bounded by READ_MAX_BYTES."""
    return read_bytes_handler.handle(settings, path, offset, length, compute_sha256)


@mcp.tool(structured_output=False)
def files_read_image(path: str, max_dimension: int = 1568) -> list:
    """Read a PNG, JPEG or WebP image and return it as MCP image content.

    The long edge is reduced to max_dimension (32-2000 px) and the result is
    kept under IMAGE_MAX_OUTPUT_BYTES. Same path checks as the other reads.
    """
    return read_image_handler.handle(settings, path, max_dimension)


@mcp.tool()
def files_snapshot(paths: list[str], compute_sha256: bool = False) -> dict:
    """Return existence/type/size (and optional sha256) for multiple paths."""
    return snapshot_handler.handle(settings, paths, compute_sha256)


@mcp.tool()
def files_search_workspace(paths: list[str], pattern: str, is_regex: bool = False,
                            case_mode: str = "smart", globs: list[str] | None = None,
                            max_hits: int | None = None) -> dict:
    """Search across files. Uses ripgrep when available, falls back to Python regex."""
    return search_workspace_handler.handle(settings, paths, pattern, is_regex,
                                           case_mode, globs, max_hits)


@mcp.tool()
def files_search_in_file(path: str, pattern: str, is_regex: bool = False,
                          case_mode: str = "smart", context_before: int = 3,
                          context_after: int = 3, max_hits: int = 50) -> dict:
    """Search inside a single file and return matches with context windows."""
    return search_in_file_handler.handle(settings, path, pattern, is_regex, case_mode,
                                         context_before, context_after, max_hits)


@mcp.tool()
def files_write_text(path: str, text: str, expected_sha256: str | None = None,
                     create: bool = False, encoding: str = "utf-8") -> dict:
    """Write UTF-8 text to a file. Requires WRITE_ALLOWLIST; create=true required to create."""
    return write_text_handler.handle(settings, path, text, expected_sha256, create, encoding)


@mcp.tool()
def files_append_text(path: str, text: str, expected_sha256: str | None = None,
                      create: bool = False, encoding: str = "utf-8") -> dict:
    """Append UTF-8 text to the end of a file without rewriting it.

    Requires WRITE_ALLOWLIST; create=true required to create a new file.
    Optional expected_sha256 guards against the current content before appending.
    """
    return append_text_handler.handle(settings, path, text, expected_sha256,
                                      create, encoding)


@mcp.tool()
def files_replace(path: str, search: str, replace: str,
                  expected_count: int | None = None,
                  expected_sha256: str | None = None,
                  encoding: str = "utf-8") -> dict:
    """Exact (literal) string replace with occurrence anchoring.

    Robust point edit that does not depend on the diff parser. By default
    requires `search` to occur exactly once; set expected_count for N edits.
    Fails atomically (no write) if the count does not match. Requires
    WRITE_ALLOWLIST. Optional expected_sha256 guard.
    """
    return replace_text_handler.handle(settings, path, search, replace,
                                       expected_count, expected_sha256, encoding)


@mcp.tool()
def files_write_bytes_base64(path: str, data_base64: str,
                             expected_sha256: str | None = None,
                             create: bool = False) -> dict:
    """Write base64-encoded bytes. Requires WRITE_ALLOWLIST."""
    return write_bytes_handler.handle(settings, path, data_base64, expected_sha256, create)


@mcp.tool()
def files_mkdir(path: str, parents: bool = True, exist_ok: bool = True) -> dict:
    """Create a directory under CREATE_ALLOWLIST. parents and exist_ok are honored."""
    return mkdir_dir_handler.handle(settings, path, parents, exist_ok)


@mcp.tool()
def files_apply_patch(path: str, unified_diff: str, expected_sha256: str,
                      create_if_missing: bool = False, dry_run: bool = False) -> dict:
    """Apply a unified diff to a file with SHA-256 expected guard."""
    return apply_patch_handler.handle(settings, path, unified_diff, expected_sha256,
                                      create_if_missing, dry_run)


@mcp.tool()
def files_delete_file(path: str, expected_sha256: str | None = None,
                      missing_ok: bool = False) -> dict:
    """Delete a file. Optional expected_sha256 guard."""
    return delete_file_handler.handle(settings, path, expected_sha256, missing_ok)


@mcp.tool()
def files_delete_dir(path: str, recursive: bool = False, missing_ok: bool = False) -> dict:
    """Delete a directory. recursive=true requires the tree to pass the denylist check."""
    return delete_dir_handler.handle(settings, path, recursive, missing_ok)


@mcp.tool()
def files_move(src: str, dst: str, overwrite: bool = False) -> dict:
    """Move/rename a file or directory under WORKSPACE_ROOT."""
    return move_path_handler.handle(settings, src, dst, overwrite)


@mcp.tool()
def files_copy(src: str, dst: str, overwrite: bool = False) -> dict:
    """Copy a file or directory under WORKSPACE_ROOT."""
    return copy_path_handler.handle(settings, src, dst, overwrite)


@mcp.tool()
def files_info() -> dict:
    """Return the resolved workspace_root and runtime limits/allowlists."""
    return info_handler.handle(settings)


@mcp.tool()
def files_extract_docstrings(paths: list[str], language: str = "all") -> dict:
    """Extract docstrings from code files (Python AST, JSDoc, PHPDoc)."""
    return extract_docstrings_handler.handle(settings, paths, language)


@mcp.tool()
def files_extract_sql_schema(paths: list[str], include_mermaid: bool = True) -> dict:
    """Extract SQL schemas from .sql files (optionally with Mermaid ER diagram)."""
    return extract_sql_schema_handler.handle(settings, paths, include_mermaid)


@mcp.tool()
def files_generate_code(framework: str, code_type: str, name: str,
                        description: str, properties: dict | None = None,
                        language: str | None = None) -> dict:
    """Generate structured code for multiple frameworks (WordPress, NestJS, Express)."""
    return generate_code_handler.handle(settings, framework, code_type, name,
                                        description, properties, language)


@mcp.tool()
def files_list_tools(filter: str | None = None) -> dict:
    """List all available MCP tools with their complete schemas, parameters, and examples."""
    return list_tools_handler.handle(settings, filter)


def _run_https() -> None:
    """Sirve streamable-http con TLS terminado en este proceso.

    `mcp.run(transport="streamable-http")` (ver run_streamable_http_async en
    mcp.server.fastmcp.server) construye su propio uvicorn.Config sin exponer
    ssl_certfile/ssl_keyfile, así que para MCP_TRANSPORT=https replicamos ese
    mismo arranque a mano, añadiendo solo los dos parámetros TLS.
    """
    import anyio
    import uvicorn

    app = mcp.streamable_http_app()
    config = uvicorn.Config(
        app,
        host=settings.mcp_host,
        port=settings.mcp_port,
        log_level=settings.log_level.lower(),
        ssl_certfile=settings.mcp_ssl_certfile,
        ssl_keyfile=settings.mcp_ssl_keyfile,
    )
    server = uvicorn.Server(config)
    anyio.run(server.serve)


def run() -> None:
    """Console-script entrypoint (matches pyproject [project.scripts]).

    Transporte elegido por la constante de contenedor MCP_TRANSPORT (ver
    core/config.py, ENV en Dockerfile o `docker run -e`):
      stdio (default) : uso actual con Claude Desktop, sin red — comportamiento
                         sin cambios para quien no setee la variable.
      http            : streamable-http en claro (MCP_HOST/MCP_PORT), para
                         correr detrás de un reverse proxy que termine TLS.
      https           : streamable-http con TLS terminado aquí mismo, exige
                         MCP_SSL_CERTFILE/MCP_SSL_KEYFILE (validado en
                         Settings.load(), falla rápido si faltan).
    """
    if settings.mcp_transport == "stdio":
        mcp.run(transport="stdio")
    elif settings.mcp_transport == "http":
        mcp.run(transport="streamable-http")
    else:
        _run_https()


# Backward-compatible alias for `python -m main`.
main = run


if __name__ == "__main__":
    run()
