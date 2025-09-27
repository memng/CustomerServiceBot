from __future__ import annotations

import asyncio
import time
from typing import Dict, Tuple

from fastapi import HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from app.core.config import get_settings
from app.core.cache import get_redis


class _InMemoryBucket:
    """Fixed window counter implementation for rate limiting."""

    def __init__(self) -> None:
        # key -> (window_start_sec, count)
        self._store: Dict[str, Tuple[int, int]] = {}
        self._lock = asyncio.Lock()

    async def hit(self, key: str, limit: int, window_seconds: int) -> Tuple[int, int]:
        now = int(time.time())
        window_start = now - (now % window_seconds)
        async with self._lock:
            win, count = self._store.get(key, (window_start, 0))
            if win != window_start:
                win, count = window_start, 0
            count += 1
            self._store[key] = (win, count)
            return count, limit


_bucket = _InMemoryBucket()


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Simple rate limit per IP+path using a fixed window.

    Configure via Settings: `rate_limit_requests` and `rate_limit_window`.
    """

    def __init__(self, app) -> None:  # type: ignore[no-untyped-def]
        super().__init__(app)
        s = get_settings()
        self.limit = int(getattr(s, "rate_limit_requests", 0) or 0)
        self.window = int(getattr(s, "rate_limit_window", 0) or 0)
        self.redis = get_redis()

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        # Disabled when configuration not set
        if not self.limit or not self.window:
            return await call_next(request)

        client_ip = request.headers.get("x-forwarded-for") or request.client.host
        key = f"rl:{client_ip}:{request.url.path}"

        # Prefer Redis window counter when available
        if self.redis is not None:
            try:
                # Use INCR with EXPIRE for fixed-window counting
                count = await self.redis.incr(key)
                if count == 1:
                    await self.redis.expire(key, self.window)
                remaining = max(0, self.limit - count)
                if count > self.limit:
                    raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Rate limit exceeded")
                response = await call_next(request)
                response.headers["X-RateLimit-Limit"] = str(self.limit)
                response.headers["X-RateLimit-Remaining"] = str(remaining)
                response.headers["X-RateLimit-Window"] = str(self.window)
                return response
            except HTTPException:
                raise
            except Exception:
                # Fallback to memory on Redis error
                pass

        count, limit = await _bucket.hit(key, self.limit, self.window)
        remaining = max(0, limit - count)
        if count > limit:
            raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Rate limit exceeded")
        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = str(limit)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        response.headers["X-RateLimit-Window"] = str(self.window)
        return response
