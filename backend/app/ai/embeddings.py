from __future__ import annotations

import os
from typing import Any
from app.core.config import get_settings


class HashEmbeddings:
    def __init__(self, dim: int = 256):
        import hashlib

        self.dim = dim
        self._hashlib = hashlib

    def _vec(self, text: str) -> list[float]:
        h = self._hashlib.sha256(text.encode("utf-8")).digest()
        data = (h * ((self.dim // len(h)) + 1))[: self.dim]
        return [((b / 255.0) * 2.0 - 1.0) for b in data]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._vec(t) for t in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._vec(text)


def get_embeddings() -> Any:
    """Choose embeddings backend.

    - If `OPENAI_API_KEY` is set and `langchain_openai` is installed, use `OpenAIEmbeddings`.
    - Otherwise, fallback to deterministic `HashEmbeddings`.
    """
    s = get_settings()
    api_key = s.openai_api_key or os.environ.get("OPENAI_API_KEY")
    if api_key:
        try:
            from langchain_openai import OpenAIEmbeddings
            kwargs: dict[str, Any] = {"api_key": api_key}
            if s.openai_base_url:
                kwargs["base_url"] = s.openai_base_url
            return OpenAIEmbeddings(**kwargs)
        except Exception:
            pass
    return HashEmbeddings()
