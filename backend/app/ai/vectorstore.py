from __future__ import annotations

import hashlib
import os
from functools import lru_cache
from typing import List, Optional

from app.ai.embeddings import get_embeddings


def _persist_dir() -> str:
    base = os.environ.get("CHROMA_DIR") or os.path.join("backend", "data", "chroma")
    os.makedirs(base, exist_ok=True)
    return base


@lru_cache(maxsize=128)
def get_vectorstore(tenant_id: int):
    try:
        from langchain_community.vectorstores import Chroma
    except Exception:
        return None

    embeddings = get_embeddings()
    persist_directory = os.path.join(_persist_dir(), str(tenant_id))
    os.makedirs(persist_directory, exist_ok=True)
    # Use a deterministic collection name per tenant
    collection_name = f"kb_{tenant_id}"
    try:
        vs = Chroma(collection_name=collection_name, embedding_function=embeddings, persist_directory=persist_directory)
    except Exception:
        return None
    return vs


def add_texts(tenant_id: int, texts: List[str], metadatas: Optional[List[dict]] = None, ids: Optional[List[str]] = None) -> int:
    vs = get_vectorstore(tenant_id)
    if vs is None:
        return 0
    try:
        vs.add_texts(texts=texts, metadatas=metadatas, ids=ids)
        return len(texts)
    finally:
        try:
            vs.persist()
        except Exception:
            pass


def similarity_search(tenant_id: int, query: str, k: int = 3) -> List[str]:
    vs = get_vectorstore(tenant_id)
    if vs is None:
        return []
    try:
        docs = vs.similarity_search(query, k=k)
        return [d.page_content for d in docs]
    except Exception:
        return []


def delete_doc_texts(tenant_id: int, doc_id: int) -> int:
    vs = get_vectorstore(tenant_id)
    if vs is None:
        return 0
    try:
        # Prefer metadata-based deletion; if unsupported, ignore
        vs.delete(where={"doc_id": doc_id})
        vs.persist()
        return 1
    except Exception:
        return 0
