from __future__ import annotations

from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db_session, get_tenant_id
from app.models import Agent, User
from pydantic import BaseModel, Field


router = APIRouter(prefix="/agents", tags=["agents"])

# status mapping to align with TINYINT storage
STATUS_MAP = {1: "available", 2: "away", 3: "busy"}
REVERSE_STATUS_MAP = {v: k for k, v in STATUS_MAP.items()}


class AgentCreate(BaseModel):
    name: str = Field(..., min_length=1)


class AgentOut(BaseModel):
    id: int
    name: str
    status: str
    user_id: int


@router.post("/register", response_model=AgentOut, status_code=201)
async def register_agent(
    payload: AgentCreate,
    db: AsyncSession = Depends(get_db_session),
    tenant_id: int = Depends(get_tenant_id),
    user=Depends(get_current_user),
) -> Any:
    # one agent per user
    res = await db.execute(
        select(Agent).where(Agent.tenant_id == tenant_id, Agent.user_id == user["uid"])
    )
    agent = res.scalar_one_or_none()
    if agent is None:
        agent = Agent(
            tenant_id=tenant_id,
            user_id=user["uid"],
            name=payload.name,
            agent_code=f"a{tenant_id}-{user['uid']}",
            status=1,
        )
        db.add(agent)
        await db.commit()
        await db.refresh(agent)
    return AgentOut(id=agent.id, name=agent.name, status=STATUS_MAP.get(agent.status, "available"), user_id=agent.user_id)


@router.get("/list", response_model=List[AgentOut])
async def list_agents(
    db: AsyncSession = Depends(get_db_session),
    tenant_id: int = Depends(get_tenant_id),
    user=Depends(get_current_user),
) -> Any:
    res = await db.execute(select(Agent).where(Agent.tenant_id == tenant_id))
    rows = res.scalars().all()
    return [AgentOut(id=a.id, name=a.name, status=STATUS_MAP.get(a.status, "available"), user_id=a.user_id) for a in rows]


class StatusUpdate(BaseModel):
    status: str = Field(..., pattern="^(available|away|busy)$")


@router.post("/status", response_model=AgentOut)
async def update_status(
    payload: StatusUpdate,
    db: AsyncSession = Depends(get_db_session),
    tenant_id: int = Depends(get_tenant_id),
    user=Depends(get_current_user),
):
    res = await db.execute(select(Agent).where(Agent.tenant_id == tenant_id, Agent.user_id == user["uid"]))
    agent = res.scalar_one_or_none()
    if agent is None:
        raise HTTPException(status_code=404, detail="Not an agent")
    agent.status = REVERSE_STATUS_MAP[payload.status]
    await db.commit()
    await db.refresh(agent)
    return AgentOut(id=agent.id, name=agent.name, status=STATUS_MAP.get(agent.status, "available"), user_id=agent.user_id)
