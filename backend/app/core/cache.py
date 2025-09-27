from __future__ import annotations

from functools import lru_cache
from typing import Any, Optional
import time

from app.core.config import get_settings


@lru_cache(maxsize=1)
def _make_redis() -> Any | None:
    url = get_settings().redis_url
    if not url:
        return None
    try:
        import redis.asyncio as redis  # type: ignore

        return redis.from_url(url, decode_responses=True)
    except Exception:
        return None


def get_redis() -> Any | None:
    return _make_redis()


class _MemoryCache:
    def __init__(self) -> None:
        # key -> (value, expire_ts or None)
        self._store: dict[str, tuple[str, Optional[float]]] = {}

    async def get(self, key: str) -> Optional[str]:
        v = self._store.get(key)
        if not v:
            return None
        value, expire_at = v
        if expire_at is not None and time.time() > expire_at:
            # expired
            self._store.pop(key, None)
            return None
        return value

    async def set(self, key: str, value: str, expire: Optional[int] = None) -> bool:
        expire_at = (time.time() + expire) if expire else None
        self._store[key] = (value, expire_at)
        return True

    async def delete(self, key: str) -> int:
        return 1 if self._store.pop(key, None) else 0

    async def exists(self, key: str) -> bool:
        return (await self.get(key)) is not None


class CacheManager:
    """Redis-backed cache with in-memory fallback."""

    def __init__(self) -> None:
        self._redis = get_redis()
        self._mem = _MemoryCache() if self._redis is None else None

    async def get(self, key: str) -> Optional[str]:
        if self._redis is not None:
            try:
                return await self._redis.get(key)
            except Exception:
                pass
        return await self._mem.get(key)  # type: ignore[union-attr]

    async def set(self, key: str, value: str, expire: Optional[int] = None) -> bool:
        if self._redis is not None:
            try:
                if expire:
                    await self._redis.setex(key, expire, value)
                else:
                    await self._redis.set(key, value)
                return True
            except Exception:
                pass
        return await self._mem.set(key, value, expire)  # type: ignore[union-attr]

    async def delete(self, key: str) -> int:
        if self._redis is not None:
            try:
                return int(await self._redis.delete(key))
            except Exception:
                pass
        return await self._mem.delete(key)  # type: ignore[union-attr]

    async def exists(self, key: str) -> bool:
        if self._redis is not None:
            try:
                return bool(await self._redis.exists(key))
            except Exception:
                pass
        return await self._mem.exists(key)  # type: ignore[union-attr]


@lru_cache(maxsize=1)
def get_cache() -> CacheManager:
    return CacheManager()
