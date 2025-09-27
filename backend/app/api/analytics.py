from __future__ import annotations

from typing import Any, Dict

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db_session, get_tenant_id, require_roles, get_current_user
from app.models import Conversation, Message, KnowledgeDoc, Ticket, Agent, User


router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/summary")
async def summary(
    db: AsyncSession = Depends(get_db_session),
    tenant_id: int = Depends(get_tenant_id),
    _=Depends(require_roles("admin")),
) -> Dict[str, Any]:
    # Total counts
    counts: Dict[str, int] = {}
    for model, key in [
        (Conversation, "conversations"),
        (Message, "messages"),
        (KnowledgeDoc, "knowledge_docs"),
        (Ticket, "tickets"),
        (Agent, "agents"),
        (User, "users"),
    ]:
        stmt = select(func.count()).select_from(model)
        if hasattr(model, "tenant_id"):
            stmt = stmt.where(getattr(model, "tenant_id") == tenant_id)
        if model is Message:
            # via conversation
            stmt = (
                select(func.count())
                .select_from(Message)
                .join(Conversation, Conversation.id == Message.conversation_id)
                .where(Conversation.tenant_id == tenant_id)
            )
        res = await db.execute(stmt)
        counts[key] = int(res.scalar() or 0)

    # Ticket status breakdown
    res = await db.execute(
        select(Ticket.status, func.count()).where(Ticket.tenant_id == tenant_id).group_by(Ticket.status)
    )
    status_rows = res.all()
    ticket_by_status = {row[0]: int(row[1] or 0) for row in status_rows}

    return {
        "counts": counts,
        "ticket_by_status": ticket_by_status,
    }

