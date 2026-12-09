# MCP Tool Introspection & Schema Documentation

## Overview

**mcp-filesystem** ahora proporciona **introspección completa** de todas sus herramientas MCP a través de dos canales:

1. **Herramienta MCP**: `files_list_tools` - Consultas dinámicas en tiempo de ejecución
2. **Documento JSON**: `tools.schema.json` - Especificación estática y completa

Esto permite que la IA (y otros clientes MCP) **descubran dinámicamente** qué puede hacer el servidor sin depender de documentación externa.

## 1. Herramienta de Introspección: `files_list_tools`

### Descripción

```
List all available MCP tools with their complete schemas, 
parameters, and examples
```

### Parámetros

```python
files_list_tools(
    filter: str | None = None
) -> dict
```

**`filter`** (opcional):
- Filtrar por categoría: `"read"`, `"write"`, `"search"`, `"generate"`, `"introspection"`
- O por patrón de nombre: `"search"` → devuelve `files_search_workspace` y `files_search_in_file`

### Respuesta

```json
{
  "ok": true,
  "data": {
    "tools": [
      {
        "name": "files_generate_code",
        "description": "Generate structured code...",
        "parameters": {
          "framework": {
            "type": "string",
            "enum": ["wordpress", "nestjs", "express"],
            "required": true
          },
          ...
        },
        "examples": [...],
        "security": {...}
      },
      ...
    ],
    "count": 23,
    "categories": {
      "read": [...],
      "write": [...],
      "search": [...],
      "generate": [...],
      "introspection": [...]
    },
    "error_codes": {
      "VALIDATION_ERROR": "Invalid input parameters",
      "NOT_FOUND": "File or directory not found",
      ...
    },
    "version": "0.2.0",
    "server": "mcp-filesystem"
  },
  "meta": {
    "duration_ms": 0.5
  }
}
```

### Ejemplos de Uso

#### 1. Listar todas las herramientas

```python
# La IA descubre qué puede hacer el servidor
result = files_list_tools()
# → Devuelve todos los 23 tools con esquemas completos
```

#### 2. Filtrar por categoría

```python
# "Dame solo las herramientas de lectura"
result = files_list_tools(filter="read")
# → 12 herramientas: list_dir, find, glob, read_raw, search_in_file, etc.

# "Dame solo las de escritura"
result = files_list_tools(filter="write")
# → 8 herramientas: write_text, mkdir, delete_file, copy, etc.

# "¿Qué herramientas de generación tienes?"
result = files_list_tools(filter="generate")
# → 1 herramienta: files_generate_code
```

#### 3. Filtrar por patrón de nombre

```python
# "Dame todas las herramientas de búsqueda"
result = files_list_tools(filter="search")
# → 2 herramientas: files_search_workspace, files_search_in_file

# "¿Qué hay de lectura?"
result = files_list_tools(filter="read")
# → 12 herramientas que incluyen "read"
```

## 2. Documento Schema JSON: `tools.schema.json`

### Propósito

Archivo estático que documenta **todas** las herramientas MCP con:
- Parámetros completos
- Tipos y valores por defecto
- Ejemplos de entrada/salida
- Códigos de error
- Información de seguridad
- Categorización

### Estructura

```json
{
  "version": "0.2.0",
  "server": "mcp-filesystem",
  "description": "FastMCP server...",
  "tools": [
    {
      "name": "files_list_dir",
      "description": "...",
      "parameters": {
        "path": {
          "type": "string",
          "required": true
        },
        ...
      },
      "returns": {...},
      "examples": [...]
    },
    ...
  ],
  "error_codes": {
    "VALIDATION_ERROR": "...",
    ...
  },
  "categories": {
    "read": ["files_list_dir", "files_find", ...],
    "write": ["files_write_text", ...],
    ...
  },
  "security": {
    "allowlists": {...},
    "limits": {...},
    "guards": {...}
  }
}
```

### Beneficios

✅ **Versión de verdad única**: Un archivo JSON que documenta la realidad
✅ **Legible por máquina**: AI/clientes pueden parsear y validar
✅ **Autocomplementar**: Los clientes MCP pueden generar código basado en schema
✅ **Documentación integrada**: Ejemplos, tipos, valores por defecto
✅ **Sin duplicación**: Una sola fuente de verdad (no docstrings + JSON)

## 3. Categorización de Herramientas

Las 23 herramientas se agrupan en 5 categorías:

### `read` (12 herramientas)
Operaciones de solo lectura, seguras:
- `files_list_dir`, `files_find`, `files_glob`
- `files_stat`, `files_read_raw`, `files_read_lines`
- `files_read_bytes_base64`, `files_snapshot`
- `files_extract_docstrings`, `files_extract_sql_schema`
- `files_info`, `files_list_tools`

### `write` (8 herramientas)
Operaciones destructivas (requieren autorización):
- `files_write_text`, `files_write_bytes_base64`
- `files_mkdir`, `files_apply_patch`
- `files_delete_file`, `files_delete_dir`
- `files_move`, `files_copy`

### `search` (2 herramientas)
Búsqueda de patrones:
- `files_search_workspace`, `files_search_in_file`

### `generate` (1 herramienta)
Generación de código:
- `files_generate_code`

### `introspection` (2 herramientas)
Autoconocimiento del servidor:
- `files_list_tools`, `files_info`

## 4. Códigos de Error Estándar

Todos los errores siguen el mismo esquema:

```json
{
  "ok": false,
  "error": {
    "code": "NOT_FOUND",
    "message": "File not found: /path/to/file"
  }
}
```

**Códigos canónicos**:
- `VALIDATION_ERROR` - Parámetros inválidos
- `NOT_FOUND` - Archivo/directorio no encontrado
- `IO_ERROR` - Error de I/O (permisos, descriptor, etc.)
- `PATH_OUTSIDE_ROOT` - Intento de escape (seguridad)
- `PATH_DENIED` - Ruta explícitamente denegada
- `WRITE_NOT_ALLOWED` - Escritura no permitida en este directorio
- `CREATE_NOT_ALLOWED` - Creación no permitida
- `PERMISSION_DENIED` - Permiso denegado
- `UNSUPPORTED_LANGUAGE` - Lenguaje/framework no soportado
- `SHA_MISMATCH` - Modificación concurrente detectada
- `LIMIT_EXCEEDED` - Límite de operación excedido
- `PATCH_FAILED` - El patch no pudo ser aplicado
- `INTERNAL_ERROR` - Error interno del servidor

## 5. Ventajas para la IA

### Descubrimiento Dinámico

La IA no necesita conocer todas las herramientas de antemano:

```python
# La IA puede preguntar qué se puede hacer
tools = files_list_tools(filter="generate")
# Automáticamente sabe que existe files_generate_code
# y sus esquemas exactos de parámetros
```

### Adaptación Automática

Si se agregan nuevas herramientas:

```python
# Antes: Recompilación de prompts del sistema
# Ahora: La IA se entera automáticamente
files_list_tools()  # Devuelve todas las tools nuevas
```

### Validación de Tipos

La IA puede generar código con confianza:

```python
# Schema dice que framework es: enum ["wordpress", "nestjs", "express"]
# La IA solo genera esos valores
gen = files_generate_code(
    framework="nestjs",  # ✓ Válido
    code_type="service"
)

# No intenta con:
gen = files_generate_code(
    framework="django",  # ✗ Validado contra schema
    code_type="service"
)
```

### Ejemplos en Tiempo de Ejecución

Cada tool puede incluir ejemplos:

```json
{
  "name": "files_generate_code",
  "examples": [
    {
      "description": "Generate NestJS service",
      "input": {...},
      "output": {...}
    }
  ]
}
```

La IA aprende de ejemplos reales.

## 6. Robustez contra Cambios

### Sin Introspección (Frágil)
```
main.py registers tools
  ↓
System prompt describes tools
  ↓
Developer forgets to update docs
  ↓
AI gets outdated information 💥
```

### Con Introspección (Robusto)
```
main.py registers tools
  ↓
tools.schema.json auto-updated
  ↓
files_list_tools() devuelve verdad única
  ↓
AI siempre tiene info actual ✅
```

## 7. Testing

Se incluyen 10 pruebas para introspección:

```bash
pytest tests/test_list_tools.py -v

✓ test_list_all_tools
✓ test_tools_have_required_fields
✓ test_categories_are_consistent
✓ test_error_codes_present
✓ test_filter_by_category_read
✓ test_filter_by_category_write
✓ test_filter_by_category_generate
✓ test_filter_by_tool_name_pattern
✓ test_schema_file_exists
✓ test_response_includes_metadata
```

## 8. Próximos Pasos

### Mejoras Futuras

1. **Validación en tiempo de compilación**
   - Verificar que main.py esté sincronizado con tools.schema.json
   - Pre-deploy check

2. **OpenAPI/GraphQL Generation**
   - Generar OpenAPI schema de las herramientas
   - Generar GraphQL schema

3. **Client SDK Generation**
   - Generar Python/TypeScript SDK automáticamente
   - Basado en tools.schema.json

4. **Rate Limiting por Categoría**
   - Límites diferentes para read vs write
   - Expuestos vía schema

## 9. Referencias

- **MCP Specification**: https://modelcontextprotocol.io
- **FastMCP**: https://github.com/modelcontextprotocol/python-sdk
- **tools.schema.json**: Archivo de especificación (este servidor)
- **files_list_tools**: Herramienta de introspección (este servidor)

## Resumen

| Aspecto | Antes | Ahora |
|---------|-------|-------|
| **Descubrimiento** | Manual en docs | Dinámico vía `files_list_tools` |
| **Fuente de verdad** | Múltiples (docstrings, README) | Una (tools.schema.json) |
| **Extensibilidad** | Requiere cambios manuales | Automático |
| **Robustez** | Frágil a cambios | Resistente |
| **Ejemplos** | En docs separados | En schema con cada tool |
| **Validación** | Manual | Automática |

---

**Conclusión**: Con introspección, el servidor **se describe a sí mismo**. La IA (y otros clientes) siempre tienen información actualizada y verificada. ✅
