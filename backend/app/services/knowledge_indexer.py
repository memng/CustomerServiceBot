from __future__ import annotations

import math
import re
from collections import Counter, defaultdict
from typing import Dict, Iterable, Tuple

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import KnowledgeDoc
from app.models.knowledge_index import KnowledgeTerm


TOKEN_RE = re.compile(r"[A-Za-z0-9]+|[\u4e00-\u9fff]")


def tokenize(text: str) -> Iterable[str]:
    if not text:
        return []
    return (t.lower() for t in TOKEN_RE.findall(text))


async def index_document(session: AsyncSession, tenant_id: int, doc: KnowledgeDoc) -> None:
    await session.execute(delete(KnowledgeTerm).where(KnowledgeTerm.doc_id == doc.id))
    # Combine title and content with a small title boost
    tokens = list(tokenize((doc.title or "") + "\n" + (doc.content or "")))
    if not tokens:
        await session.commit()
        return
    counts = Counter(tokens)
    total = sum(counts.values())

    # Approximate IDF per term using tenant-wide doc frequency
    term_df: Dict[str, int] = {}
    for term in counts.keys():
        q = select(func.count(func.distinct(KnowledgeTerm.doc_id))).where(
            KnowledgeTerm.tenant_id == tenant_id, KnowledgeTerm.term == term
        )
        res = await session.execute(q)
        term_df[term] = int(res.scalar() or 0)

    # Compute weights TF * IDF
    to_insert: list[KnowledgeTerm] = []
    for term, cnt in counts.items():
        tf = cnt / total
        idf = 1.0 / (1.0 + term_df.get(term, 0))
        weight = tf * idf
        to_insert.append(
            KnowledgeTerm(tenant_id=tenant_id, doc_id=doc.id, term=term, weight=weight)
        )

    session.add_all(to_insert)
    await session.commit()


async def reindex_tenant(session: AsyncSession, tenant_id: int) -> int:
    # Clear all terms for tenant and rebuild
    await session.execute(delete(KnowledgeTerm).where(KnowledgeTerm.tenant_id == tenant_id))
    res = await session.execute(select(KnowledgeDoc).where(KnowledgeDoc.tenant_id == tenant_id))
    docs = res.scalars().all()
    for doc in docs:
        await index_document(session, tenant_id, doc)
    return len(docs)

