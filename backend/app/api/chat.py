from __future__ import annotations

import uuid
from typing import Any, List
import asyncio

from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy import select
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db_session, get_tenant_id
from app.models import Conversation, Message, Agent
from app.schemas.chat import (
    ConversationCreate,
    ConversationOut,
    MessageCreate,
    MessageOut,
)
from app.ai.agent import AIAgent
from app.ai.transfer import need_human_transfer
from app.models.ticket import Ticket
from app.core.database import AsyncSessionLocal
from app.core.config import get_settings


router = APIRouter(prefix="/chat", tags=["chat"])


@router.get("/conversations", response_model=List[ConversationOut])
async def list_conversations(
    db: AsyncSession = Depends(get_db_session),
    user=Depends(get_current_user),
    tenant_id: int = Depends(get_tenant_id),
) -> Any:
    q = (
        select(Conversation)
        .where(Conversation.tenant_id == tenant_id)
        .where(Conversation.user_id == user["uid"])  # per-user list
        .order_by(Conversation.created_at.desc())
        .limit(20)
    )
    res = await db.execute(q)
    rows = res.scalars().all()
    return [
        ConversationOut(
            id=c.id,
            session_id=c.session_id,
            title=c.title,
            status=c.status,
            created_at=c.created_at,
        )
        for c in rows
    ]


@router.post("/conversations", response_model=ConversationOut, status_code=201)
async def create_conversation(
    payload: ConversationCreate,
    db: AsyncSession = Depends(get_db_session),
    user=Depends(get_current_user),
    tenant_id: int = Depends(get_tenant_id),
) -> Any:
    conv = Conversation(
        tenant_id=tenant_id,
        user_id=user["uid"],
        session_id=str(uuid.uuid4()),
        title=payload.title or "新对话",
        status="active",
    )
    db.add(conv)
    await db.commit()
    await db.refresh(conv)
    return ConversationOut(
        id=conv.id,
        session_id=conv.session_id,
        title=conv.title,
        status=conv.status,
        created_at=conv.created_at,
    )


def _conversation_guard(conv: Conversation, tenant_id: int, user_id: int) -> None:
    if conv.tenant_id != tenant_id or conv.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")


@router.get("/conversations/{conversation_id}/messages", response_model=List[MessageOut])
async def list_messages(
    conversation_id: int = Path(..., ge=1),
    db: AsyncSession = Depends(get_db_session),
    user=Depends(get_current_user),
    tenant_id: int = Depends(get_tenant_id),
) -> Any:
    conv_res = await db.execute(select(Conversation).where(Conversation.id == conversation_id))
    conv = conv_res.scalar_one_or_none()
    if conv is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    _conversation_guard(conv, tenant_id, user["uid"])  # ensure ownership

    res = await db.execute(
        select(Message).where(Message.conversation_id == conversation_id).order_by(Message.created_at.asc())
    )
    messages = res.scalars().all()
    return [
        MessageOut(id=m.id, sender_type=m.sender_type, content=m.content, created_at=m.created_at)
        for m in messages
    ]


@router.get("/sessions/{session_id}/messages", response_model=List[MessageOut])
async def list_messages_by_session(
    session_id: str,
    db: AsyncSession = Depends(get_db_session),
    user=Depends(get_current_user),
    tenant_id: int = Depends(get_tenant_id),
) -> Any:
    conv_res = await db.execute(
        select(Conversation).where(Conversation.session_id == session_id, Conversation.tenant_id == tenant_id)
    )
    conv = conv_res.scalar_one_or_none()
    if conv is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    # 允许：会话所属用户；或租户管理员；或被分配到该会话工单的客服
    permitted = False
    if conv.tenant_id == tenant_id and conv.user_id == user["uid"]:
        permitted = True
    elif user.get("role") == "admin":
        permitted = True
    else:
        # 检查该会话是否存在属于本租户且分配给当前客服的开放工单
        t_res = await db.execute(select(Ticket).where(Ticket.tenant_id == tenant_id, Ticket.session_id == session_id))
        tickets = t_res.scalars().all()
        if tickets:
            a_res = await db.execute(select(Agent).where(Agent.tenant_id == tenant_id, Agent.user_id == user["uid"]))
            ag = a_res.scalar_one_or_none()
            if ag and any(t.assigned_agent_id == ag.id for t in tickets):
                permitted = True
    if not permitted:
        raise HTTPException(status_code=403, detail="Forbidden")

    res = await db.execute(
        select(Message).where(Message.conversation_id == conv.id).order_by(Message.created_at.asc())
    )
    messages = res.scalars().all()
    return [
        MessageOut(id=m.id, sender_type=m.sender_type, content=m.content, created_at=m.created_at)
        for m in messages
    ]


@router.post("/conversations/{conversation_id}/messages", response_model=MessageOut, status_code=201)
async def send_message(
    payload: MessageCreate,
    conversation_id: int = Path(..., ge=1),
    db: AsyncSession = Depends(get_db_session),
    user=Depends(get_current_user),
    tenant_id: int = Depends(get_tenant_id),
) -> Any:
    conv_res = await db.execute(select(Conversation).where(Conversation.id == conversation_id))
    conv = conv_res.scalar_one_or_none()
    if conv is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    _conversation_guard(conv, tenant_id, user["uid"])  # ensure ownership

    # Determine if this is the first user message to trigger auto title
    res_count = await db.execute(select(Message).where(Message.conversation_id == conversation_id))
    first_message = len(res_count.scalars().all()) == 0

    msg = Message(conversation_id=conversation_id, sender_type="user", content=payload.content)
    db.add(msg)
    await db.commit()
    await db.refresh(msg)

    # Generate AI reply in background to speed up response
    try:
        if get_settings().streaming_enabled:
            asyncio.create_task(
                _bg_generate_ai_stream(
                    tenant_id,
                    conv.session_id,
                    conversation_id,
                    user["uid"],
                    payload.content,
                )
            )
        else:
            asyncio.create_task(
                _bg_generate_ai_and_save(
                    tenant_id,
                    conv.session_id,
                    conversation_id,
                    user["uid"],
                    payload.content,
                )
            )
        # Auto title generation in background (best-effort)
        if first_message and (not conv.title or conv.title == "新对话"):
            asyncio.create_task(_bg_generate_title(conversation_id, payload.content))
    except Exception:
        pass

    # Heuristic human transfer trigger -> create ticket (pending)
    try:
        if need_human_transfer(payload.content):
            # Reuse existing open ticket if present
            open_status = {"pending", "assigned", "in_progress"}
            res = await db.execute(
                select(Ticket).where(Ticket.tenant_id == tenant_id, Ticket.session_id == conv.session_id)
            )
            existing = [t for t in res.scalars().all() if t.status in open_status]
            if existing:
                ticket = existing[0]
            else:
                ticket = Ticket(
                    tenant_id=tenant_id,
                    session_id=conv.session_id,
                    user_id=user["uid"],
                    title="用户请求人工",
                    description=payload.content,
                    priority="high",
                    status="pending",
                )
                db.add(ticket)
                await db.commit()
                await db.refresh(ticket)
            # Notify user via WS about ticket creation
            try:
                from app.ws.manager import manager

                await manager.notify_user(user["uid"], {"type": "ticket_created", "ticket_id": ticket.id, "session_id": conv.session_id})
            except Exception:
                pass
    except Exception:
        pass

    return MessageOut(id=msg.id, sender_type=msg.sender_type, content=msg.content, created_at=msg.created_at)


async def _bg_generate_ai_and_save(
    tenant_id: int,
    session_id: str,
    conversation_id: int,
    user_id: int,
    user_text: str,
) -> None:
    """Background task to generate AI reply and persist to DB.

    Runs on the FastAPI event loop; uses its own DB session.
    """
    async with AsyncSessionLocal() as session:
        try:
            agent = AIAgent()
            reply = await agent.generate_reply(tenant_id, session_id, user_text)
            ai_msg = Message(conversation_id=conversation_id, sender_type="ai", content=reply.text)
            session.add(ai_msg)
            await session.commit()
            # Notify user via WS (best-effort)
            try:
                from app.ws.manager import manager

                await manager.notify_user(
                    user_id,
                    {
                        "type": "new_message",
                        "conversation_id": conversation_id,
                        "message": {
                            "id": ai_msg.id,
                            "sender_type": ai_msg.sender_type,
                            "content": ai_msg.content,
                            "created_at": ai_msg.created_at.isoformat(),
                        },
                    },
                )
            except Exception:
                pass
        except Exception:
            # Swallow background errors to avoid crashing the loop
            pass


async def _bg_generate_ai_stream(
    tenant_id: int,
    session_id: str,
    conversation_id: int,
    user_id: int,
    user_text: str,
) -> None:
    """Background streaming AI generation with WS token push.

    Protocol: ai_stream_start / ai_stream_delta / ai_stream_end / ai_stream_error
    """
    from app.ws.manager import manager
    async with AsyncSessionLocal() as session:
        ai_msg: Message | None = None
        try:
            # placeholder message
            ai_msg = Message(conversation_id=conversation_id, sender_type="ai", content="")
            session.add(ai_msg)
            await session.commit()
            await session.refresh(ai_msg)

            # notify start
            try:
                await manager.notify_user(
                    user_id,
                    {"type": "ai_stream_start", "conversation_id": conversation_id, "message_id": ai_msg.id},
                )
            except Exception:
                pass

            agent = AIAgent()

            async def on_token(delta: str) -> None:
                try:
                    await manager.notify_user(
                        user_id,
                        {
                            "type": "ai_stream_delta",
                            "conversation_id": conversation_id,
                            "message_id": ai_msg.id,
                            "delta": delta,
                        },
                    )
                except Exception:
                    pass

            resp = await agent.generate_reply_stream(tenant_id, session_id, user_text, on_token)

            # persist final
            ai_msg.content = resp.text
            session.add(ai_msg)
            await session.commit()

            # notify end with final content
            try:
                await manager.notify_user(
                    user_id,
                    {
                        "type": "ai_stream_end",
                        "conversation_id": conversation_id,
                        "message_id": ai_msg.id,
                        "content": resp.text,
                    },
                )
            except Exception:
                pass
        except Exception:
            try:
                await manager.notify_user(
                    user_id,
                    {
                        "type": "ai_stream_error",
                        "conversation_id": conversation_id,
                        "message_id": getattr(ai_msg, "id", None),
                        "error": "streaming_failed",
                    },
                )
            except Exception:
                pass


class TitleUpdate(BaseModel):
    title: str


@router.put("/conversations/{conversation_id}/title", response_model=ConversationOut)
async def update_conversation_title(
    payload: TitleUpdate,
    conversation_id: int = Path(..., ge=1),
    db: AsyncSession = Depends(get_db_session),
    user=Depends(get_current_user),
    tenant_id: int = Depends(get_tenant_id),
) -> Any:
    conv_res = await db.execute(select(Conversation).where(Conversation.id == conversation_id))
    conv = conv_res.scalar_one_or_none()
    if conv is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    _conversation_guard(conv, tenant_id, user["uid"])  # ensure ownership
    new_title = (payload.title or "").strip()
    if not new_title:
        raise HTTPException(status_code=400, detail="Title cannot be empty")
    conv.title = new_title[:80]
    await db.commit()
    await db.refresh(conv)
    return ConversationOut(
        id=conv.id,
        session_id=conv.session_id,
        title=conv.title,
        status=conv.status,
        created_at=conv.created_at,
    )


async def _bg_generate_title(conversation_id: int, user_text: str) -> None:
    """Best-effort background title generation and update."""
    from app.core.database import AsyncSessionLocal
    async with AsyncSessionLocal() as session:
        try:
            # load conversation
            res = await session.execute(select(Conversation).where(Conversation.id == conversation_id))
            conv = res.scalar_one_or_none()
            if not conv:
                return
            from app.ai.agent import AIAgent

            agent = AIAgent()
            title = await agent.generate_title(user_text)
            if title and title != conv.title:
                conv.title = title[:80]
                await session.commit()
        except Exception:
            pass


class TransferOut(BaseModel):
    ticket_id: int
    status: str


@router.post("/conversations/{conversation_id}/transfer", response_model=TransferOut)
async def transfer_to_human(
    conversation_id: int = Path(..., ge=1),
    db: AsyncSession = Depends(get_db_session),
    user=Depends(get_current_user),
    tenant_id: int = Depends(get_tenant_id),
) -> Any:
    """用户主动请求转人工：为该会话创建（或复用未关闭的）工单，并通过 WS 通知用户。

    幂等：如果该会话已有未关闭的工单（pending/assigned/in_progress），则复用现有工单。
    """
    conv_res = await db.execute(select(Conversation).where(Conversation.id == conversation_id))
    conv = conv_res.scalar_one_or_none()
    if conv is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    _conversation_guard(conv, tenant_id, user["uid"])  # ensure ownership

    # try reuse existing open ticket for this session
    open_status = {"pending", "assigned", "in_progress"}
    res = await db.execute(
        select(Ticket).where(Ticket.tenant_id == tenant_id, Ticket.session_id == conv.session_id)
    )
    existing = [t for t in res.scalars().all() if t.status in open_status]
    if existing:
        ticket = existing[0]
    else:
        ticket = Ticket(
            tenant_id=tenant_id,
            session_id=conv.session_id,
            user_id=user["uid"],
            title="用户请求人工",
            description=None,
            priority="high",
            status="pending",
        )
        db.add(ticket)
        await db.commit()
        await db.refresh(ticket)

    # best-effort notify via WS
    try:
        from app.ws.manager import manager

        await manager.notify_user(user["uid"], {"type": "ticket_created", "ticket_id": ticket.id, "session_id": conv.session_id})
    except Exception:
        pass

    return TransferOut(ticket_id=ticket.id, status=ticket.status)
