from __future__ import annotations

from typing import List, Tuple


class ConversationMemory:
    """In-memory conversation history placeholder for MVP/testing."""

    def __init__(self) -> None:
        self._store: dict[str, List[Tuple[str, str]]] = {}

    async def append(self, session_id: str, role: str, content: str) -> None:
        self._store.setdefault(session_id, []).append((role, content))

    async def last(self, session_id: str, n: int = 10) -> List[Tuple[str, str]]:
        return self._store.get(session_id, [])[-n:]

