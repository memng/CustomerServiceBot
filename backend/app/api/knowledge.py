from __future__ import annotations

from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException, Query, status, Path, UploadFile, File
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db_session, get_tenant_id
from app.models.knowledge import KnowledgeDoc
from pydantic import BaseModel, Field
from app.services.knowledge_indexer import index_document, reindex_tenant
from app.services.chunking import split_text
from app.ai.vectorstore import add_texts, delete_doc_texts
import asyncio
from app.tasks.vectorize import vectorize_document_task, run_vectorize_document


router = APIRouter(prefix="/knowledge", tags=["knowledge"])


class KnowledgeCreate(BaseModel):
    title: str = Field(..., min_length=1)
    content: str = Field(..., min_length=1)


class KnowledgeOut(BaseModel):
    id: int
    title: str
    content: str


@router.post("/docs", response_model=KnowledgeOut, status_code=201)
async def create_doc(
    payload: KnowledgeCreate,
    db: AsyncSession = Depends(get_db_session),
    tenant_id: int = Depends(get_tenant_id),
    user=Depends(get_current_user),
) -> Any:
    doc = KnowledgeDoc(tenant_id=tenant_id, title=payload.title, content=payload.content)
    db.add(doc)
    await db.commit()
    await db.refresh(doc)
    # Index directly; or dispatch background vectorization task if broker configured
    await index_document(db, tenant_id, doc)
    try:
        vectorize_document_task.delay(tenant_id, doc.id)
    except Exception:
        # fallback in-process: schedule non-blocking coroutine on current loop
        asyncio.create_task(run_vectorize_document(tenant_id, doc.id))
    return KnowledgeOut(id=doc.id, title=doc.title, content=doc.content)


@router.get("/docs", response_model=List[KnowledgeOut])
async def list_docs(
    q: str | None = Query(None),
    db: AsyncSession = Depends(get_db_session),
    tenant_id: int = Depends(get_tenant_id),
    user=Depends(get_current_user),
) -> Any:
    stmt = select(KnowledgeDoc).where(KnowledgeDoc.tenant_id == tenant_id)
    if q:
        stmt = stmt.where((KnowledgeDoc.title.ilike(f"%{q}%")) | (KnowledgeDoc.content.ilike(f"%{q}%")))
    res = await db.execute(stmt)
    docs = res.scalars().all()
    return [KnowledgeOut(id=d.id, title=d.title, content=d.content) for d in docs]


class PageOut(BaseModel):
    items: List[KnowledgeOut]
    total: int


@router.get("/docs/page", response_model=PageOut)
async def list_docs_page(
    q: str | None = Query(None),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db_session),
    tenant_id: int = Depends(get_tenant_id),
    user=Depends(get_current_user),
) -> Any:
    base = select(KnowledgeDoc).where(KnowledgeDoc.tenant_id == tenant_id)
    if q:
        base = base.where((KnowledgeDoc.title.ilike(f"%{q}%")) | (KnowledgeDoc.content.ilike(f"%{q}%")))
    # total
    res_all = await db.execute(base)
    all_docs = res_all.scalars().all()
    total = len(all_docs)
    # page
    offset = (page - 1) * size
    items = all_docs[offset : offset + size]
    return PageOut(items=[KnowledgeOut(id=d.id, title=d.title, content=d.content) for d in items], total=total)


@router.post("/reindex")
async def rebuild_index(
    db: AsyncSession = Depends(get_db_session),
    tenant_id: int = Depends(get_tenant_id),
    user=Depends(get_current_user),
):
    count = await reindex_tenant(db, tenant_id)
    # Rebuild vector store by deleting and re-adding chunks per doc
    try:
        res = await db.execute(select(KnowledgeDoc).where(KnowledgeDoc.tenant_id == tenant_id))
        docs = res.scalars().all()
        vcount = 0
        for d in docs:
            try:
                delete_doc_texts(tenant_id, d.id)
                chunks = split_text(d.content)
                if chunks:
                    add_texts(
                        tenant_id,
                        chunks,
                        metadatas=[{"doc_id": d.id, "title": d.title, "chunk_index": i} for i, _ in enumerate(chunks)],
                        ids=[f"doc:{d.id}:chunk:{i}" for i, _ in enumerate(chunks)],
                    )
                    vcount += len(chunks)
            except Exception:
                continue
    except Exception:
        vcount = 0
    return {"indexed": count, "vectors": vcount}


class KnowledgeBatchItem(BaseModel):
    title: str
    content: str


@router.post("/docs/batch")
async def batch_create_docs(
    items: List[KnowledgeBatchItem],
    db: AsyncSession = Depends(get_db_session),
    tenant_id: int = Depends(get_tenant_id),
    user=Depends(get_current_user),
):
    created = 0
    for it in items:
        doc = KnowledgeDoc(tenant_id=tenant_id, title=it.title, content=it.content)
        db.add(doc)
        await db.commit()
        await db.refresh(doc)
        created += 1
        await index_document(db, tenant_id, doc)
        try:
            delete_doc_texts(tenant_id, doc.id)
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
    return {"created": created}


class KnowledgeUpdate(BaseModel):
    title: str
    content: str


@router.put("/docs/{doc_id}", response_model=KnowledgeOut)
async def update_doc(
    payload: KnowledgeUpdate,
    doc_id: int = Path(..., ge=1),
    db: AsyncSession = Depends(get_db_session),
    tenant_id: int = Depends(get_tenant_id),
    user=Depends(get_current_user),
) -> Any:
    res = await db.execute(select(KnowledgeDoc).where(KnowledgeDoc.id == doc_id, KnowledgeDoc.tenant_id == tenant_id))
    doc = res.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    doc.title = payload.title
    doc.content = payload.content
    await db.commit()
    await db.refresh(doc)

    await index_document(db, tenant_id, doc)
    try:
        vectorize_document_task.delay(tenant_id, doc.id)
    except Exception:
        asyncio.create_task(run_vectorize_document(tenant_id, doc.id))
    return KnowledgeOut(id=doc.id, title=doc.title, content=doc.content)


@router.delete("/docs/{doc_id}")
async def delete_doc(
    doc_id: int = Path(..., ge=1),
    db: AsyncSession = Depends(get_db_session),
    tenant_id: int = Depends(get_tenant_id),
    user=Depends(get_current_user),
):
    res = await db.execute(select(KnowledgeDoc).where(KnowledgeDoc.id == doc_id, KnowledgeDoc.tenant_id == tenant_id))
    doc = res.scalar_one_or_none()
    if not doc:
        return {"deleted": 0}
    await db.delete(doc)
    await db.commit()
    try:
        delete_doc_texts(tenant_id, doc_id)
    except Exception:
        pass
    return {"deleted": 1}


@router.post("/upload")
async def upload_docs(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db_session),
    tenant_id: int = Depends(get_tenant_id),
    user=Depends(get_current_user),
):
    filename = file.filename or "uploaded"
    content_bytes = await file.read()
    text = content_bytes.decode("utf-8", errors="ignore")
    created = 0
    # CSV: title,content columns
    if filename.lower().endswith(".csv"):
        import csv
        from io import StringIO

        reader = csv.DictReader(StringIO(text))
        for row in reader:
            title = (row.get("title") or row.get("Title") or "Untitled").strip()
            body = (row.get("content") or row.get("Content") or "").strip()
            if not body:
                continue
            doc = KnowledgeDoc(tenant_id=tenant_id, title=title, content=body)
            db.add(doc)
            await db.commit()
            await db.refresh(doc)
            try:
                vectorize_document_task.delay(tenant_id, doc.id)
            except Exception:
                asyncio.create_task(run_vectorize_document(tenant_id, doc.id))
            created += 1
    else:
        # Markdown or plain text: first non-empty line as title
        lines = [l.strip("\r") for l in text.split("\n")]
        title_line = next((l.lstrip("# ") for l in lines if l.strip()), filename)
        doc = KnowledgeDoc(tenant_id=tenant_id, title=title_line[:80], content=text)
        db.add(doc)
        await db.commit()
        await db.refresh(doc)
        try:
            vectorize_document_task.delay(tenant_id, doc.id)
        except Exception:
            asyncio.create_task(run_vectorize_document(tenant_id, doc.id))
        created = 1

    return {"created": created}
