from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException, Path as FPath, Query, UploadFile, File, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db_session, get_tenant_id
from app.core.config import get_settings
from app.models import Conversation, Message
from app.schemas.chat import MessageCreate, MessageOut


router = APIRouter(prefix="/messages", tags=["messages"])


def _conversation_guard(conv: Conversation, tenant_id: int, user_id: int) -> None:
    if conv.tenant_id != tenant_id or conv.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")


class PageOutMessages(dict):
    def __init__(self, items: List[MessageOut], total: int) -> None:  # type: ignore[no-untyped-def]
        super().__init__({"items": items, "total": total})


@router.get("/conversations/{conversation_id}")
async def get_messages_page(
    conversation_id: int = FPath(..., ge=1),
    page: int = Query(1, ge=1),
    size: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db_session),
    user=Depends(get_current_user),
    tenant_id: int = Depends(get_tenant_id),
) -> Any:
    # Verify conversation ownership
    conv_res = await db.execute(select(Conversation).where(Conversation.id == conversation_id))
    conv = conv_res.scalar_one_or_none()
    if conv is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    _conversation_guard(conv, tenant_id, user["uid"])  # ensure ownership

    res_all = await db.execute(select(Message).where(Message.conversation_id == conversation_id).order_by(Message.created_at.asc()))
    all_msgs = res_all.scalars().all()
    total = len(all_msgs)
    start = (page - 1) * size
    items = all_msgs[start : start + size]
    return PageOutMessages(
        items=[MessageOut(id=m.id, sender_type=m.sender_type, content=m.content, created_at=m.created_at) for m in items],
        total=total,
    )


class MessageSend(MessageCreate):
    conversation_id: int


@router.post("/", response_model=MessageOut, status_code=201)
async def send_message_generic(
    payload: MessageSend,
    db: AsyncSession = Depends(get_db_session),
    user=Depends(get_current_user),
    tenant_id: int = Depends(get_tenant_id),
) -> Any:
    # Reuse the same logic as chat.send_message but allow generic endpoint
    conv_res = await db.execute(select(Conversation).where(Conversation.id == payload.conversation_id))
    conv = conv_res.scalar_one_or_none()
    if conv is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    _conversation_guard(conv, tenant_id, user["uid"])  # ensure ownership

    msg = Message(conversation_id=payload.conversation_id, sender_type="user", content=payload.content)
    db.add(msg)
    await db.commit()
    await db.refresh(msg)
    return MessageOut(id=msg.id, sender_type=msg.sender_type, content=msg.content, created_at=msg.created_at)


@router.delete("/{message_id}")
async def delete_message(
    message_id: int = FPath(..., ge=1),
    db: AsyncSession = Depends(get_db_session),
    user=Depends(get_current_user),
    tenant_id: int = Depends(get_tenant_id),
) -> Any:
    # Fetch message and its conversation to verify ownership and tenant
    mres = await db.execute(select(Message).where(Message.id == message_id))
    msg = mres.scalar_one_or_none()
    if msg is None:
        return {"deleted": 0}
    cres = await db.execute(select(Conversation).where(Conversation.id == msg.conversation_id))
    conv = cres.scalar_one_or_none()
    if conv is None:
        return {"deleted": 0}
    _conversation_guard(conv, tenant_id, user["uid"])  # ensure ownership
    if msg.sender_type != "user":
        raise HTTPException(status_code=403, detail="Cannot delete non-user messages")
    await db.delete(msg)
    await db.commit()
    return {"deleted": 1}


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    user=Depends(get_current_user),
    tenant_id: int = Depends(get_tenant_id),
) -> Any:
    settings = get_settings()
    # Validate file type
    filename = file.filename or "uploaded"
    suffix = os.path.splitext(filename)[1].lower()
    # Normalize allowed extensions from settings (list or comma-separated string)
    raw_allowed = getattr(settings, "allowed_file_types", [])
    if isinstance(raw_allowed, str):
        allowed = {ext.strip().lower() for ext in raw_allowed.split(",") if ext.strip()}
    elif isinstance(raw_allowed, list):
        allowed = {str(ext).lower() for ext in raw_allowed}
    else:
        allowed = set()
    if allowed and suffix not in allowed:
        raise HTTPException(status_code=400, detail="File type not allowed")

    content = await file.read()
    if settings.max_file_size and len(content) > int(settings.max_file_size):
        raise HTTPException(status_code=400, detail="File too large")

    # Build path: <upload_dir>/<tenant_id>/
    base = Path(settings.upload_dir)
    target_dir = base / str(tenant_id)
    target_dir.mkdir(parents=True, exist_ok=True)

    # Sanitize filename
    safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", filename)
    path = target_dir / safe_name
    # Avoid overwrite
    i = 1
    stem, ext = os.path.splitext(safe_name)
    while path.exists():
        path = target_dir / f"{stem}_{i}{ext}"
        i += 1
    with path.open("wb") as f:
        f.write(content)

    return {
        "filename": filename,
        "stored_as": path.name,
        "size": len(content),
        "content_type": file.content_type,
        "tenant_id": tenant_id,
        "url": f"/files/{tenant_id}/{path.name}",  # placeholder if static mounted
    }
