"""Transporte MCP (MCP_TRANSPORT: stdio|http|https, constante de contenedor).

Cubre Settings.load() (validación de la env var) y main.run()/_run_https()
(que cada modo dispatche por el camino correcto, sin levantar un servidor
real: mcp.run/uvicorn.Server se sustituyen por dobles de prueba).
"""
from __future__ import annotations

import importlib

import pytest

from core.config import Settings


def _load_settings_con_transporte(monkeypatch, tmp_path, **env):
    """Settings.load() aislado en tmp_path, con control fino del bloque de
    env vars de transporte (limpiadas primero para no heredar las del SO)."""
    monkeypatch.setenv("WORKSPACE_ROOT", str(tmp_path))
    for key in ("MCP_TRANSPORT", "MCP_HOST", "MCP_PORT", "MCP_SSL_CERTFILE", "MCP_SSL_KEYFILE"):
        monkeypatch.delenv(key, raising=False)
    for key, value in env.items():
        monkeypatch.setenv(key, value)
    return Settings.load()


def test_settings_transporte_default_es_stdio(monkeypatch, tmp_path):
    s = _load_settings_con_transporte(monkeypatch, tmp_path)
    assert s.mcp_transport == "stdio"
    assert s.mcp_host == "0.0.0.0"
    assert s.mcp_port == 8000
    assert s.mcp_ssl_certfile is None
    assert s.mcp_ssl_keyfile is None


def test_settings_transporte_http_lee_host_y_puerto(monkeypatch, tmp_path):
    s = _load_settings_con_transporte(
        monkeypatch, tmp_path, MCP_TRANSPORT="http", MCP_HOST="127.0.0.1", MCP_PORT="9000",
    )
    assert s.mcp_transport == "http"
    assert s.mcp_host == "127.0.0.1"
    assert s.mcp_port == 9000
    assert s.mcp_ssl_certfile is None
    assert s.mcp_ssl_keyfile is None


def test_settings_transporte_normaliza_mayusculas_y_espacios(monkeypatch, tmp_path):
    s = _load_settings_con_transporte(monkeypatch, tmp_path, MCP_TRANSPORT="  HTTP  ")
    assert s.mcp_transport == "http"


def test_settings_transporte_invalido_se_rechaza(monkeypatch, tmp_path):
    with pytest.raises(ValueError, match="MCP_TRANSPORT"):
        _load_settings_con_transporte(monkeypatch, tmp_path, MCP_TRANSPORT="carrier-pigeon")


def test_settings_transporte_https_sin_certs_se_rechaza(monkeypatch, tmp_path):
    with pytest.raises(ValueError, match="MCP_SSL_CERTFILE"):
        _load_settings_con_transporte(monkeypatch, tmp_path, MCP_TRANSPORT="https")


def test_settings_transporte_https_solo_certfile_se_rechaza(monkeypatch, tmp_path):
    with pytest.raises(ValueError, match="MCP_SSL_CERTFILE"):
        _load_settings_con_transporte(
            monkeypatch, tmp_path, MCP_TRANSPORT="https", MCP_SSL_CERTFILE="/certs/cert.pem",
        )


def test_settings_transporte_https_con_certs_ok(monkeypatch, tmp_path):
    s = _load_settings_con_transporte(
        monkeypatch, tmp_path, MCP_TRANSPORT="https",
        MCP_SSL_CERTFILE="/certs/cert.pem", MCP_SSL_KEYFILE="/certs/key.pem",
    )
    assert s.mcp_transport == "https"
    assert s.mcp_ssl_certfile == "/certs/cert.pem"
    assert s.mcp_ssl_keyfile == "/certs/key.pem"


def _reload_main_con_transporte(monkeypatch, tmp_path, **extra_env):
    """Recarga main.py con WORKSPACE_ROOT en tmp_path y el bloque de env vars
    de transporte controlado para cada escenario."""
    monkeypatch.setenv("WORKSPACE_ROOT", str(tmp_path))
    for key in ("MCP_TRANSPORT", "MCP_HOST", "MCP_PORT", "MCP_SSL_CERTFILE", "MCP_SSL_KEYFILE"):
        monkeypatch.delenv(key, raising=False)
    for key, value in extra_env.items():
        monkeypatch.setenv(key, value)
    import main as main_mod

    importlib.reload(main_mod)
    return main_mod


def test_run_stdio_es_el_default_y_no_cambia_el_comportamiento_previo(monkeypatch, tmp_path):
    main_mod = _reload_main_con_transporte(monkeypatch, tmp_path)  # sin MCP_TRANSPORT
    llamadas = []
    monkeypatch.setattr(
        main_mod.mcp, "run", lambda transport=None, mount_path=None: llamadas.append(transport)
    )
    main_mod.run()
    assert llamadas == ["stdio"]


def test_run_http_delega_en_mcp_run_streamable_http(monkeypatch, tmp_path):
    main_mod = _reload_main_con_transporte(monkeypatch, tmp_path, MCP_TRANSPORT="http")
    llamadas = []
    monkeypatch.setattr(
        main_mod.mcp, "run", lambda transport=None, mount_path=None: llamadas.append(transport)
    )
    main_mod.run()
    assert llamadas == ["streamable-http"]


def test_run_https_delega_en_run_https_no_en_mcp_run(monkeypatch, tmp_path):
    cert = tmp_path / "cert.pem"
    key = tmp_path / "key.pem"
    cert.write_text("cert")
    key.write_text("key")
    main_mod = _reload_main_con_transporte(
        monkeypatch, tmp_path, MCP_TRANSPORT="https",
        MCP_SSL_CERTFILE=str(cert), MCP_SSL_KEYFILE=str(key),
    )
    llamadas_run_https = []
    llamadas_mcp_run = []
    monkeypatch.setattr(main_mod, "_run_https", lambda: llamadas_run_https.append(True))
    monkeypatch.setattr(
        main_mod.mcp, "run", lambda transport=None, mount_path=None: llamadas_mcp_run.append(transport)
    )
    main_mod.run()
    assert llamadas_run_https == [True]
    assert llamadas_mcp_run == []  # mcp.run() no soporta TLS: https no debe pasar por ahí.


def test_run_https_arma_uvicorn_config_con_tls(monkeypatch, tmp_path):
    """_run_https existe porque mcp.run(transport="streamable-http") construye
    su propio uvicorn.Config sin exponer ssl_certfile/ssl_keyfile (ver
    run_streamable_http_async en mcp.server.fastmcp.server). Este test valida
    que el Config que arma _run_https sí trae host/port/TLS correctos."""
    import uvicorn

    cert = tmp_path / "cert.pem"
    key = tmp_path / "key.pem"
    cert.write_text("cert")
    key.write_text("key")
    main_mod = _reload_main_con_transporte(
        monkeypatch, tmp_path, MCP_TRANSPORT="https",
        MCP_SSL_CERTFILE=str(cert), MCP_SSL_KEYFILE=str(key),
        MCP_HOST="127.0.0.1", MCP_PORT="8443",
    )

    capturado: dict = {}

    class FakeServer:
        def __init__(self, config):
            capturado["config"] = config

        async def serve(self):
            capturado["served"] = True

    monkeypatch.setattr(uvicorn, "Server", FakeServer)
    main_mod._run_https()

    config = capturado["config"]
    assert config.host == "127.0.0.1"
    assert config.port == 8443
    assert config.ssl_certfile == str(cert)
    assert config.ssl_keyfile == str(key)
    assert capturado.get("served") is True
