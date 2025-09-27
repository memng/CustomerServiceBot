from __future__ import annotations

import asyncio
import json
from typing import Dict, Set

from fastapi import WebSocket


class ConnectionManager:
    def __init__(self) -> None:
        # user_id -> set of WebSocket
        self._conns: Dict[int, Set[WebSocket]] = {}
        self._lock = asyncio.Lock()

    async def connect(self, user_id: int, ws: WebSocket) -> None:
        async with self._lock:
            self._conns.setdefault(user_id, set()).add(ws)

    async def disconnect(self, user_id: int, ws: WebSocket) -> None:
        async with self._lock:
            conns = self._conns.get(user_id)
            if not conns:
                return
            conns.discard(ws)
            if not conns:
                self._conns.pop(user_id, None)

    async def notify_user(self, user_id: int, payload: dict) -> None:
        # Send to all active websockets for this user; tolerate disconnected sockets
        conns: Set[WebSocket] | None = None
        async with self._lock:
            conns = set(self._conns.get(user_id, set()))
        if not conns:
            return
        data = json.dumps(payload, ensure_ascii=False)
        to_remove: list[WebSocket] = []
        for ws in conns:
            try:
                await ws.send_text(data)
            except Exception:
                to_remove.append(ws)
        if to_remove:
            async with self._lock:
                for ws in to_remove:
                    try:
                        self._conns.get(user_id, set()).discard(ws)
                    except Exception:
                        pass


manager = ConnectionManager()

