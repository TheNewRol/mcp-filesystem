# MCP Filesystem Server

Servidor MCP en Python 3.12+ para navegar y manipular archivos dentro de un `WORKSPACE_ROOT` controlado. Expone 23 tools sobre stdio (FastMCP) cubriendo listado, lectura, búsqueda, escritura, borrado, copia/mover, parches unificados, extracción de docstrings/esquemas, generación de código, e introspección de herramientas, todo bajo un sandbox de allowlist + denylist.

## Arquitectura

- Clean Architecture por capas:
  - `core/`: configuración, errores tipados, logging, formato de respuesta.
  - `infrastructure/`: adaptadores de filesystem, estrategias de búsqueda y extractores de docstrings/schema.
  - `features/`: vertical slices (model, use_case, handler) — una carpeta por tool MCP.
  - `shared/`: validadores de rutas, allowlist/denylist, clamps y hashing.
- Strategy Pattern:
  - `SearchStrategy` (interfaz común).
  - `RipgrepStrategy` (usa `rg --json` cuando está disponible).
  - `PythonRegexStrategy` (fallback puro Python, siempre disponible).
  - `SearchFactory` selecciona la estrategia preferida (ripgrep si existe).
  - `SearchClient` orquesta y hace fallback automático ante errores inesperados.

## Decisiones de diseño

- Dependencia única: `mcp>=1.25`. Sin clientes HTTP, BD ni librerías de patch externas.
- Toda escritura/creación pasa por `WRITE_ALLOWLIST` / `CREATE_ALLOWLIST` (CSV de prefijos relativos). Default: `tests`.
- Toda lectura/escritura pasa por el denylist (`.git/`, `.env`, `*.key`, `*.pem`, `secrets/`, …) tanto en rutas como en árboles a borrar/mover/copiar.
- SHA-256 obligatorio en `apply_patch`, opcional en `write_*` y `delete_file` para evitar carreras.

## Estructura

```text
src/
  main.py
  core/                    # config, errors, response, logging
  shared/                  # paths, denylist, allowlist, limits, hashing
  infrastructure/
    fs/                    # lister, reader, writer, patcher
    search/                # strategy + factory + client + ripgrep + python_regex
    extractors/            # python_docstring, jsdoc, phpdoc, sql_schema + factory + client
  features/
    list_dir/    find_files/   glob_multi/
    stat_file/   read_raw/     read_lines/   read_bytes_base64/   read_image/   snapshot/
    search_workspace/   search_in_file/
    write_text/   write_bytes_base64/   mkdir_dir/
    apply_patch/
    delete_file/   delete_dir/
    move_path/   copy_path/
    extract_docstrings/   extract_sql_schema/
    info/
tests/
.env.example
Dockerfile
docker-compose.yml
pyproject.toml
```

Imports usan rutas planas (`from core.config import Settings`), siguiendo la convención de `mcp-database`.

## Variables de entorno

Basado en `.env.example`:

```env
WORKSPACE_ROOT=/code
READ_MAX_BYTES=262144
IMAGE_MAX_BYTES=20971520
IMAGE_MAX_OUTPUT_BYTES=3750000
SEARCH_MAX_HITS=500
SEARCH_MAX_FILE_BYTES=1048576
WRITE_MAX_BYTES=1048576
LIST_MAX_ENTRIES=800
RG_TIMEOUT_S=8
WRITE_ALLOWLIST=tests
CREATE_ALLOWLIST=tests
MCP_LOG_LEVEL=ERROR
FASTMCP_LOG_LEVEL=ERROR
FASTMCP_DISABLE_BANNER=1
```

Notas:
- `WRITE_ALLOWLIST` y `CREATE_ALLOWLIST` son CSV de prefijos relativos al workspace. `.` significa "todo el workspace" (no recomendado en producción).
- Límites operativos clampados en el servidor — el cliente no puede pasarse del techo.
- Logging exclusivamente a stderr; stdout está reservado para el canal MCP stdio.

## Instalación y ejecución

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/Mac
source .venv/bin/activate

pip install -e .[dev]
```

Ejecutar el servidor MCP:

```bash
python -m main
# o, tras instalar:
mcp-filesystem
```

## Imagen Docker

Cada versión se publica en GitHub Container Registry para `linux/amd64` y `linux/arm64`:

```bash
docker pull ghcr.io/thenewrol/mcp-filesystem:latest
```

| Etiqueta | Cuándo se publica |
|---|---|
| `X.Y.Z`, `X.Y`, `latest` | Al crear un tag `vX.Y.Z` |
| `main`, `sha-<commit>` | En cada push a `main` |

Publicar una versión: sube `version` en `pyproject.toml`, haz commit y crea el tag:

```bash
git tag v0.2.1
git push origin v0.2.1
```

Ejemplo por HTTP, protegido con OAuth 2.1 (las variables `OAUTH_*` van en un `.env`, nunca en el compose):

```yaml
services:
  mcp-filesystem:
    image: ghcr.io/thenewrol/mcp-filesystem:0.2.0
    restart: unless-stopped
    ports:
      - "127.0.0.1:8000:8000"
    environment:
      MCP_TRANSPORT: http
      MCP_HOST: 0.0.0.0
      MCP_PORT: 8000
      WORKSPACE_ROOT: /code
      OAUTH_ISSUER_URL: ${OAUTH_ISSUER_URL}
      OAUTH_CLIENT_ID: ${OAUTH_CLIENT_ID}
      OAUTH_CLIENT_SECRET: ${OAUTH_CLIENT_SECRET}
      OAUTH_RESOURCE_SERVER_URL: ${OAUTH_RESOURCE_SERVER_URL}
    volumes:
      - ./workspace:/code
```

Sin `OAUTH_ISSUER_URL` y `OAUTH_RESOURCE_SERVER_URL` el servidor HTTP **no pide autenticación**: publícalo solo en `127.0.0.1`.

## Tools MCP disponibles (26 herramientas)

### Code exploration (5)
- `files_list_dir(path, recursive=false, glob=None, max_entries=None)`
- `files_find(paths, glob, max_hits=200)`
- `files_glob(paths, globs, max_hits=500)`
- `files_stat(path)`
- `files_snapshot(paths, compute_sha256=false)`

### Reads (4)
- `files_read_raw(path, offset=0, length=None, compute_sha256=true)`
- `files_read_lines(path, start_line=1, line_count=200, include_line_numbers=false, compute_sha256=true)`
- `files_read_bytes_base64(path, offset=0, length=None, compute_sha256=true)`
- `files_read_image(path, max_dimension=1568)` — Devuelve la imagen como contenido de imagen de MCP (no JSON), para que el modelo la vea. PNG, JPEG y WebP, detectados por contenido; reduce el lado largo a `max_dimension` (32-2000 px) y mantiene la respuesta bajo `IMAGE_MAX_OUTPUT_BYTES` (3 750 000 por defecto). Rechaza ficheros mayores que `IMAGE_MAX_BYTES` (20 MiB por defecto). Mismas comprobaciones de ruta y denylist que el resto de lecturas; un error llega como `isError` con `CODIGO: mensaje`.

### Search (2)
- `files_search_workspace(paths, pattern, is_regex=false, case_mode="smart", globs=None, max_hits=None)` — Si `globs` se omite, busca en **todos** los archivos (respetando el denylist), no en una lista fija de extensiones. Pasa `globs=["*.php"]` para acotar.
- `files_search_in_file(path, pattern, is_regex=false, case_mode="smart", context_before=3, context_after=3, max_hits=50)`

### Extractors (2, read-only, no allowlist)
- `files_extract_docstrings(paths, language="all")` — Python AST + JSDoc + PHPDoc. `language`: `all|python|js|php`.
- `files_extract_sql_schema(paths, include_mermaid=true)` — `CREATE TABLE` parser + Mermaid ER diagram.

### Writes (6, require WRITE_ALLOWLIST / CREATE_ALLOWLIST)
- `files_write_text(path, text, expected_sha256=None, create=false, encoding="utf-8")`
- `files_append_text(path, text, expected_sha256=None, create=false, encoding="utf-8")` — Anexa al final del archivo **sin reescribirlo entero**. Para añadir métodos/funciones a un archivo existente.
- `files_replace(path, search, replace, expected_count=None, expected_sha256=None, encoding="utf-8")` — Reemplazo de cadena literal exacta (no regex) con ancla de conteo. Edición puntual robusta que no depende del parser de diffs; falla atómicamente (sin escribir) si el número de ocurrencias no coincide. Por defecto exige exactamente 1.
- `files_write_bytes_base64(path, data_base64, expected_sha256=None, create=false)`
- `files_mkdir(path, parents=true, exist_ok=true)`
- `files_apply_patch(path, unified_diff, expected_sha256, create_if_missing=false, dry_run=false)` — Tolera CRLF y diferencias de whitespace de cola en el contexto, y acepta cabeceras de hunk sin rangos (`@@ @@`), infiriendo la posición por contexto.

### Destructive ops (4)
- `files_delete_file(path, expected_sha256=None, missing_ok=false)`
- `files_delete_dir(path, recursive=false, missing_ok=false)`
- `files_move(src, dst, overwrite=false)`
- `files_copy(src, dst, overwrite=false)`

### Code Generation (1)
- `files_generate_code(framework, code_type, name, description, properties=None, language=None)` — Generar código para WordPress (PHP), NestJS (TypeScript), o Express (TypeScript). Soporta clases, funciones, servicios, controladores, módulos, middleware, rutas, y DTOs.

### Introspection (2)
- `files_list_tools(filter=None)` — Listar todas las tools MCP disponibles con esquemas completos, ejemplos y códigos de error. Filtrable por categoría (`read|write|search|generate|introspection`) o nombre.
- `files_info()` — Información del workspace, límites operativos y allowlists.

## Formato de respuesta estándar

```json
{
  "ok": true,
  "data": {},
  "error": null,
  "meta": { "duration_ms": 8.2 }
}
```

Error:

```json
{
  "ok": false,
  "data": null,
  "error": {
    "code": "WRITE_NOT_ALLOWED",
    "message": "Write not allowed for this path: src/main.py"
  },
  "meta": {}
}
```

Códigos de error: `VALIDATION_ERROR`, `NOT_FOUND`, `IO_ERROR`, `PATH_OUTSIDE_ROOT`, `PATH_DENIED`, `WRITE_NOT_ALLOWED`, `CREATE_NOT_ALLOWED`, `PERMISSION_DENIED`, `UNSUPPORTED_LANGUAGE`, `SHA_MISMATCH`, `LIMIT_EXCEEDED`, `PATCH_FAILED`, `INTERNAL_ERROR`.

## Ejemplos

### `files_list_dir`

Request:

```json
{ "path": "src", "recursive": false }
```

Response:

```json
{
  "ok": true,
  "data": {
    "path": "src",
    "entries": [
      { "path": "src/mcp_filesystem", "type": "dir" }
    ],
    "truncated": false,
    "exists": true
  },
  "error": null,
  "meta": { "duration_ms": 1.4, "count": 1 }
}
```

### `files_write_text` (con guard SHA)

Request:

```json
{
  "path": "tests/new.txt",
  "text": "hello",
  "create": true
}
```

Response:

```json
{
  "ok": true,
  "data": {
    "path": "tests/new.txt",
    "old_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "new_sha256": "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824",
    "bytes_written": 5
  },
  "error": null,
  "meta": { "duration_ms": 0.5 }
}
```

### `files_search_workspace`

Request:

```json
{
  "paths": ["src"],
  "pattern": "FastMCP",
  "globs": ["*.py"]
}
```

Response:

```json
{
  "ok": true,
  "data": {
    "hits": [
      { "path": "src/mcp_filesystem/main.py", "line": 8, "col": 25, "snippet": "from mcp.server.fastmcp import FastMCP" }
    ],
    "truncated": false,
    "backend": "ripgrep"
  },
  "error": null,
  "meta": { "duration_ms": 11.0, "count": 1, "backend": "ripgrep" }
}
```

## Seguridad

- Validación estricta de rutas: rechazo de absolutos, drive letters y escapes vía `..` (`PATH_OUTSIDE_ROOT`).
- Denylist hard-coded para `.git`, `.env*`, `vendor/`, `node_modules/`, `secrets/`, `*.key`, `*.pem`, `*.p12`, `*.kdbx`.
- Allowlist requerida para escritura y creación; default conservador `tests`.
- `delete_dir(recursive=true)` valida todo el árbol y rechaza si contiene rutas denegadas o symlinks.
- `apply_patch` exige `expected_sha256` y soporta `dry_run` para validar antes de escribir.
- Search por ripgrep aplica los mismos denylist globs vía `--glob !...`.
- Logging exclusivamente a stderr.

## Tests

```bash
pytest -q
```

Cobertura mínima incluida:
- Envelope `{ok,data,error,meta}` y mapeo de excepciones a códigos.
- Validación de rutas (`resolve_in_workspace`, escapes, absolutos).
- Denylist y allowlist (write/create) con happy + denegado.
- Factory de search resuelve estrategia y siempre tiene `python` disponible.
- Operaciones destructivas: write happy, write outside allowlist, write size limit, sha mismatch, delete_dir rechaza workspace root, delete_dir rechaza subárbol con denylist.
- Handler: envelope estándar en éxito y en error (`PATH_OUTSIDE_ROOT`).

Tests de integración opcionales (contra un workspace real):

```bash
pytest -m integration
```

## Configuración en Claude Desktop

Docker:

```json
{
  "mcpServers": {
    "mcp-filesystem": {
      "command": "docker",
      "args": [
        "run", "-i", "--rm",
        "-v", "C:\\ruta\\a\\tu\\repo:/code",
        "-e", "WORKSPACE_ROOT=/code",
        "-e", "WRITE_ALLOWLIST=tests,docs",
        "-e", "CREATE_ALLOWLIST=tests,docs",
        "mcp-filesystem:latest"
      ]
    }
  }
}