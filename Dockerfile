FROM python:3.12-slim

# ripgrep is required by the RipgrepStrategy in infrastructure/search/ripgrep.py.
RUN apt-get update && apt-get install -y --no-install-recommends ripgrep \
  && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY pyproject.toml README.md ./
COPY tools.schema.json ./
COPY src ./src
RUN pip install --no-cache-dir -U pip && \
    pip install --no-cache-dir .

ENV PYTHONPATH=/app/src
ENV PYTHONUNBUFFERED=1
ENV FASTMCP_DISABLE_BANNER=1
ENV FASTMCP_LOG_LEVEL=ERROR

# Transporte (MCP_TRANSPORT, ver core/config.py): stdio|http|https.
#   Default = stdio -> `docker run -i --rm -v <repo>:/code -e WORKSPACE_ROOT=/code mcp-filesystem` no cambia.
#   http  -> streamable-http en claro, detrás de reverse proxy con TLS:
#     docker run --rm -p 8000:8000 \
#       -e MCP_TRANSPORT=http -e MCP_HOST=0.0.0.0 -e MCP_PORT=8000 \
#       -v <repo>:/code -e WORKSPACE_ROOT=/code \
#       mcp-filesystem
#   https -> streamable-http con TLS terminado en el propio contenedor
#     (monta el cert/key y apunta MCP_SSL_CERTFILE/MCP_SSL_KEYFILE a ellos):
#     docker run --rm -p 8443:8443 \
#       -v /ruta/al/cert.pem:/certs/cert.pem:ro -v /ruta/al/key.pem:/certs/key.pem:ro \
#       -e MCP_TRANSPORT=https -e MCP_HOST=0.0.0.0 -e MCP_PORT=8443 \
#       -e MCP_SSL_CERTFILE=/certs/cert.pem -e MCP_SSL_KEYFILE=/certs/key.pem \
#       -v <repo>:/code -e WORKSPACE_ROOT=/code \
#       mcp-filesystem

CMD ["python", "-m", "main"]
