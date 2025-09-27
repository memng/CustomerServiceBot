from __future__ import annotations

from typing import List
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.knowledge import KnowledgeDoc
from app.models.knowledge_index import KnowledgeTerm
from .memory import ConversationMemory
from .vectorstore import similarity_search as vs_search


class RAGRetriever:
    """Simple DB-based retrieval using LIKE search as a placeholder."""

    async def retrieve(self, session: AsyncSession, tenant_id: int, query: str, top_k: int = 3) -> List[str]:
        if not query:
            return []
        # Tokenize query and compute simple TF weights
        from app.services.knowledge_indexer import tokenize

        qtokens = list(tokenize(query))
        if not qtokens:
            return []

        # Try vector store first
        try:
            results = vs_search(tenant_id, query, k=top_k)
            if results:
                return results
        except Exception:
            pass

        # Aggregate doc scores: sum(weight) over matching terms (SQL index)
        sub = (
            select(KnowledgeTerm.doc_id, func.sum(KnowledgeTerm.weight).label("score"))
            .where(KnowledgeTerm.tenant_id == tenant_id, KnowledgeTerm.term.in_(qtokens))
            .group_by(KnowledgeTerm.doc_id)
            .order_by(func.sum(KnowledgeTerm.weight).desc())
            .limit(top_k)
            .subquery()
        )
        q = select(KnowledgeDoc, sub.c.score).join(sub, KnowledgeDoc.id == sub.c.doc_id)
        res = await session.execute(q)
        rows = res.all()
        if not rows:
            # Fallback to LIKE search
            q2 = (
                select(KnowledgeDoc)
                .where(KnowledgeDoc.tenant_id == tenant_id)
                .where(
                    (KnowledgeDoc.title.ilike(f"%{query}%"))
                    | (KnowledgeDoc.content.ilike(f"%{query}%"))
                )
                .limit(top_k)
            )
            res2 = await session.execute(q2)
            docs = res2.scalars().all()
            return [f"{d.title}: {d.content[:120]}" for d in docs]

        return [f"{d.title}: {d.content[:120]}" for (d, _score) in rows]
