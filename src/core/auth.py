"""OAuth 2.1 resource-server support.

Validates bearer tokens presented by MCP clients via RFC 7662 token
introspection against an external OAuth 2.1 Authorization Server
(for example, a self-hosted Casdoor).

This module implements only the *resource server* side of the MCP
Authorization spec: Casdoor issues and signs tokens, handles login
(email + one-time code), consent and PKCE; this server only verifies
the bearer tokens it receives on incoming requests.
"""

from __future__ import annotations

import time

import httpx
from mcp.server.auth.provider import AccessToken, TokenVerifier


class IntrospectionTokenVerifier(TokenVerifier):
    """Verifies bearer tokens via an RFC 7662 token introspection endpoint."""

    def __init__(
        self,
        *,
        introspection_endpoint: str,
        client_id: str,
        client_secret: str,
        resource_server_url: str,
        timeout_s: float = 5.0,
    ) -> None:
        self._introspection_endpoint = introspection_endpoint
        self._client_id = client_id
        self._client_secret = client_secret
        self._resource_server_url = resource_server_url
        self._timeout_s = timeout_s

    async def verify_token(self, token: str) -> AccessToken | None:
        try:
            async with httpx.AsyncClient(timeout=self._timeout_s) as client:
                response = await client.post(
                    self._introspection_endpoint,
                    data={
                        "token": token,
                        "client_id": self._client_id,
                        "client_secret": self._client_secret,
                    },
                )
                response.raise_for_status()
                payload = response.json()
        except httpx.HTTPError:
            return None

        if not payload.get("active"):
            return None

        expires_at = payload.get("exp")
        if isinstance(expires_at, (int, float)) and expires_at < time.time():
            return None

        scope = payload.get("scope") or ""
        return AccessToken(
            token=token,
            client_id=payload.get("client_id") or self._client_id,
            scopes=scope.split() if scope else [],
            expires_at=int(expires_at) if expires_at else None,
            resource=self._resource_server_url,
            subject=payload.get("sub") or payload.get("username"),
            claims=payload,
        )
