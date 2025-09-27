from __future__ import annotations

from typing import Callable

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response


class TenantMiddleware(BaseHTTPMiddleware):
    """Extract tenant id from header and put it into `request.state.tenant_id`."""

    header_name = "X-Tenant-ID"

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        tenant_id = request.headers.get(self.header_name)
        request.state.tenant_id = tenant_id
        return await call_next(request)

