from __future__ import annotations

import logging
import time
from typing import Callable

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response


logger = logging.getLogger("app.request")


class LoggingMiddleware(BaseHTTPMiddleware):
    """Simple request logging middleware with latency and status code."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        start = time.perf_counter()
        try:
            response = await call_next(request)
            return response
        finally:
            elapsed_ms = (time.perf_counter() - start) * 1000.0
            path = request.url.path
            method = request.method
            status = getattr(request.state, "_status_code", None)
            # status_code is available on response if we still have it
            # but in finally we may not. Best-effort logging.
            try:
                status = status or (response.status_code if 'response' in locals() else None)  # type: ignore[name-defined]
            except Exception:
                pass
            logger.info(f"{method} {path} -> {status} {elapsed_ms:.1f}ms")

