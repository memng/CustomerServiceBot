from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db_session, get_tenant_id, require_roles
from app.models import Agent, Conversation, Ticket, Message
from pydantic import BaseModel, Field
from app.schemas.chat import MessageOut


router = APIRouter(prefix="/tickets", tags=["tickets"])


class TicketCreate(BaseModel):
    session_id: str
    title: str
    description: str | None = None
    priority: str = Field("medium", pattern="^(low|medium|high|urgent)$")


class TicketOut(BaseModel):
    id: int
    session_id: str
    title: str
    status: str
    priority: str
    assigned_agent_id: int | None


@router.post("/", response_model=TicketOut, status_code=201)
async def create_ticket(
    payload: TicketCreate,
    db: AsyncSession = Depends(get_db_session),
    tenant_id: int = Depends(get_tenant_id),
    user=Depends(get_current_user),
) -> Any:
    ticket = Ticket(
        tenant_id=tenant_id,
        session_id=payload.session_id,
        user_id=user["uid"],
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
        status="pending",
    )
    db.add(ticket)
    await db.commit()
    await db.refresh(ticket)
    return TicketOut(
        id=ticket.id,
        session_id=ticket.session_id,
        title=ticket.title,
        status=ticket.status,
        priority=ticket.priority,
        assigned_agent_id=ticket.assigned_agent_id,
    )


@router.get("/", response_model=List[TicketOut])
async def list_tickets(
    status_filter: str | None = Query(None),
    assigned_agent_id: int | None = Query(None),
    db: AsyncSession = Depends(get_db_session),
    tenant_id: int = Depends(get_tenant_id),
    user=Depends(get_current_user),
) -> Any:
    stmt = select(Ticket).where(Ticket.tenant_id == tenant_id)
    if status_filter:
        stmt = stmt.where(Ticket.status == status_filter)
    if assigned_agent_id:
        stmt = stmt.where(Ticket.assigned_agent_id == assigned_agent_id)
    res = await db.execute(stmt)
    rows = res.scalars().all()
    return [
        TicketOut(
            id=t.id,
            session_id=t.session_id,
            title=t.title,
            status=t.status,
            priority=t.priority,
            assigned_agent_id=t.assigned_agent_id,
        )
        for t in rows
    ]


class AssignRequest(BaseModel):
    agent_id: int


@router.post("/{ticket_id}/assign", response_model=TicketOut)
async def assign_ticket(
    payload: AssignRequest,
    ticket_id: int = Path(..., ge=1),
    db: AsyncSession = Depends(get_db_session),
    tenant_id: int = Depends(get_tenant_id),
    user=Depends(require_roles("admin")),
) -> Any:
    res = await db.execute(select(Ticket).where(Ticket.id == ticket_id, Ticket.tenant_id == tenant_id))
    ticket = res.scalar_one_or_none()
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    # verify agent
    res = await db.execute(select(Agent).where(Agent.id == payload.agent_id, Agent.tenant_id == tenant_id))
    agent = res.scalar_one_or_none()
    if agent is None:
        raise HTTPException(status_code=404, detail="Agent not found")

    ticket.assigned_agent_id = agent.id
    ticket.status = "assigned"
    ticket.assigned_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(ticket)
    return TicketOut(
        id=ticket.id,
        session_id=ticket.session_id,
        title=ticket.title,
        status=ticket.status,
        priority=ticket.priority,
        assigned_agent_id=ticket.assigned_agent_id,
    )


@router.post("/{ticket_id}/take", response_model=TicketOut)
async def take_ticket(
    ticket_id: int = Path(..., ge=1),
    db: AsyncSession = Depends(get_db_session),
    tenant_id: int = Depends(get_tenant_id),
    user=Depends(get_current_user),
) -> Any:
    """客服接单：将未分配工单分配给当前客服。

    仅允许 agent 调用；若已分配给他人则返回 409。
    """
    res = await db.execute(select(Ticket).where(Ticket.id == ticket_id, Ticket.tenant_id == tenant_id))
    ticket = res.scalar_one_or_none()
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    # find agent record for current user
    ares = await db.execute(select(Agent).where(Agent.tenant_id == tenant_id, Agent.user_id == user["uid"]))
    agent = ares.scalar_one_or_none()
    if agent is None:
        raise HTTPException(status_code=403, detail="Only agent can take ticket")

    if ticket.assigned_agent_id and ticket.assigned_agent_id != agent.id:
        raise HTTPException(status_code=409, detail="Ticket already assigned")

    if not ticket.assigned_agent_id:
        ticket.assigned_agent_id = agent.id
        ticket.status = "assigned"
    await db.commit()
    await db.refresh(ticket)
    return TicketOut(
        id=ticket.id,
        session_id=ticket.session_id,
        title=ticket.title,
        status=ticket.status,
        priority=ticket.priority,
        assigned_agent_id=ticket.assigned_agent_id,
    )


class ReplyIn(BaseModel):
    content: str = Field(..., min_length=1)


@router.post("/{ticket_id}/reply", response_model=MessageOut)
async def agent_reply(
    payload: ReplyIn,
    ticket_id: int = Path(..., ge=1),
    db: AsyncSession = Depends(get_db_session),
    tenant_id: int = Depends(get_tenant_id),
    user=Depends(get_current_user),
) -> Any:
    """客服或管理员对工单所在会话进行回复，作为 'agent' 消息写入聊天记录。"""
    # load ticket
    res = await db.execute(select(Ticket).where(Ticket.id == ticket_id, Ticket.tenant_id == tenant_id))
    ticket = res.scalar_one_or_none()
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    # load conversation by session_id
    cres = await db.execute(select(Conversation).where(Conversation.session_id == ticket.session_id, Conversation.tenant_id == tenant_id))
    conv = cres.scalar_one_or_none()
    if conv is None:
        raise HTTPException(status_code=404, detail="Conversation not found")

    # permission: admin or assigned agent
    permitted = False
    if user.get("role") == "admin":
        permitted = True
    else:
        ares = await db.execute(select(Agent).where(Agent.tenant_id == tenant_id, Agent.user_id == user["uid"]))
        agent = ares.scalar_one_or_none()
        if agent and ticket.assigned_agent_id == agent.id:
            permitted = True
    if not permitted:
        raise HTTPException(status_code=403, detail="Forbidden")

    # write agent message
    msg = Message(conversation_id=conv.id, sender_type="agent", content=payload.content)
    db.add(msg)
    await db.commit()
    await db.refresh(msg)

    # notify user by WS
    try:
        from app.ws.manager import manager

        await manager.notify_user(
            conv.user_id,
            {
                "type": "new_message",
                "conversation_id": conv.id,
                "message": {
                    "id": msg.id,
                    "sender_type": msg.sender_type,
                    "content": msg.content,
                    "created_at": msg.created_at.isoformat(),
                },
            },
        )
    except Exception:
        pass

    return MessageOut(id=msg.id, sender_type=msg.sender_type, content=msg.content, created_at=msg.created_at)


class StatusUpdate(BaseModel):
    status: str = Field(..., pattern="^(pending|assigned|in_progress|resolved|closed|cancelled)$")


@router.post("/{ticket_id}/status", response_model=TicketOut)
async def update_ticket_status(
    payload: StatusUpdate,
    ticket_id: int = Path(..., ge=1),
    db: AsyncSession = Depends(get_db_session),
    tenant_id: int = Depends(get_tenant_id),
    user=Depends(get_current_user),
) -> Any:
    res = await db.execute(select(Ticket).where(Ticket.id == ticket_id, Ticket.tenant_id == tenant_id))
    ticket = res.scalar_one_or_none()
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    # allow admin or assigned agent to change
    permitted = False
    if user.get("role") == "admin":
        permitted = True
    else:
        # find agent id for this user
        ares = await db.execute(select(Agent).where(Agent.tenant_id == tenant_id, Agent.user_id == user["uid"]))
        agent = ares.scalar_one_or_none()
        if agent and ticket.assigned_agent_id == agent.id:
            permitted = True
    if not permitted:
        raise HTTPException(status_code=403, detail="Forbidden")

    ticket.status = payload.status
    await db.commit()
    await db.refresh(ticket)
    return TicketOut(
        id=ticket.id,
        session_id=ticket.session_id,
        title=ticket.title,
        status=ticket.status,
        priority=ticket.priority,
        assigned_agent_id=ticket.assigned_agent_id,
    )
