from __future__ import annotations

from celery import shared_task
from sqlalchemy import select

from app.core.database import AsyncSessionLocal
from app.models.knowledge import KnowledgeDoc
from app.services.chunking import split_text
from app.ai.vectorstore import add_texts, delete_doc_texts
from app.services.knowledge_indexer import index_document


async def run_vectorize_document(tenant_id: int, doc_id: int) -> str:
    async with AsyncSessionLocal() as session:
        res = await session.execute(select(KnowledgeDoc).where(KnowledgeDoc.id == doc_id))
        doc = res.scalar_one_or_none()
        if not doc:
            return "not_found"
        await index_document(session, tenant_id, doc)
        try:
            delete_doc_texts(tenant_id, doc_id)
            chunks = split_text(doc.content)
            if chunks:
                add_texts(
                    tenant_id,
                    chunks,
                    metadatas=[{"doc_id": doc.id, "title": doc.title, "chunk_index": i} for i, _ in enumerate(chunks)],
                    ids=[f"doc:{doc.id}:chunk:{i}" for i, _ in enumerate(chunks)],
                )
        except Exception:
            pass
        return "ok"


@shared_task(name="vectorize_document")
def vectorize_document_task(tenant_id: int, doc_id: int) -> str:
    # Celery worker context: safe to create and close its own event loop
    import asyncio
    try:
        loop = asyncio.get_running_loop()
        # If we're already inside an event loop (e.g., eager mode in FastAPI), schedule it.
        loop.create_task(run_vectorize_document(tenant_id, doc_id))
        return "scheduled"
    except RuntimeError:
        # No running loop: safe to run to completion
        return asyncio.run(run_vectorize_document(tenant_id, doc_id))
