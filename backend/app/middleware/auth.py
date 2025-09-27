from __future__ import annotations

from typing import Set

from fastapi import HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from app.core.config import get_settings
from app.core.security import decode_token


class AuthMiddleware(BaseHTTPMiddleware):
    """Optional Bearer auth middleware.

    - When `auth_middleware_enabled` is True in settings, enforce Bearer auth for
      all non-public paths. Otherwise, only attach context if a valid token is present.
    - Sets `request.state.current_user` and ensures `request.state.tenant_id` is populated
      from token when header is missing.
    """

    def __init__(self, app) -> None:  # type: ignore[no-untyped-def]
        super().__init__(app)
        s = get_settings()
        self.enabled = bool(getattr(s, "auth_middleware_enabled", False))
        # public paths (exact match or prefix tuples)
        base_public: Set[str] = {
            "/health",
            "/openapi.json",
            "/docs",
            "/redoc",
            "/ws/chat",  # ws auth handled differently
            "/ws/notifications",
        }
        # normalize config-provided lists (comma-separated or JSON/list)
        def _norm(val):
            if isinstance(val, str):
                return [x.strip() for x in val.split(",") if x.strip()]
            if isinstance(val, list):
                return [str(x).strip() for x in val if str(x).strip()]
            return []

        extra_paths = _norm(getattr(s, "auth_public_paths", []))
        self.public_exact = set(base_public) | set(extra_paths)

        self.api_prefix = s.api_prefix.rstrip("/")
        default_prefixes = [
            f"{self.api_prefix}/auth/login",
            f"{self.api_prefix}/auth/register",
        ]
        extra_prefixes = _norm(getattr(s, "auth_public_prefixes", []))
        self.public_prefix = tuple(default_prefixes + extra_prefixes)

    def _is_public(self, path: str) -> bool:
        if path in self.public_exact:
            return True
        for p in self.public_prefix:
            if path.startswith(p):
                return True
        # static files are public
        if path.startswith("/files/"):
            return True
        return False

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        # Try to parse Authorization if present
        authz = request.headers.get("authorization") or request.headers.get("Authorization")
        payload = None
        if authz and authz.lower().startswith("bearer "):
            token = authz.split(" ", 1)[1].strip()
            try:
                payload = decode_token(token)
                request.state.current_user = payload
                # If no tenant header, set from token
                if not getattr(request.state, "tenant_id", None) and payload.get("tid") is not None:
                    request.state.tenant_id = str(payload.get("tid"))
            except Exception:
                # invalid token
                if self.enabled and not self._is_public(request.url.path):
                    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

        # Enforce when enabled
        if self.enabled and not self._is_public(request.url.path):
            if payload is None:
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")

        return await call_next(request)
