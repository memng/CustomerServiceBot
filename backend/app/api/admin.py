from __future__ import annotations

from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException, Path, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db_session, require_roles, get_tenant_id
from app.models import User, Agent


router = APIRouter(prefix="/admin", tags=["admin"])


class UserOut(BaseModel):
    id: int
    username: str
    role: str
    status: int


@router.get("/users", response_model=List[UserOut])
async def list_users(
    db: AsyncSession = Depends(get_db_session),
    tenant_id: int = Depends(get_tenant_id),
    user=Depends(require_roles("admin")),
) -> Any:
    res = await db.execute(select(User).where(User.tenant_id == tenant_id))
    rows = res.scalars().all()
    return [UserOut(id=u.id, username=u.username, role=u.role, status=u.status) for u in rows]


class RoleUpdate(BaseModel):
    role: str = Field(..., pattern=r"^(admin|agent|user)$")


@router.post("/users/{user_id}/role", response_model=UserOut)
async def update_user_role(
    payload: RoleUpdate,
    user_id: int = Path(..., ge=1),
    db: AsyncSession = Depends(get_db_session),
    tenant_id: int = Depends(get_tenant_id),
    _=Depends(require_roles("admin")),
) -> Any:
    res = await db.execute(
        select(User).where(User.id == user_id, User.tenant_id == tenant_id)
    )
    target = res.scalar_one_or_none()
    if target is None:
        raise HTTPException(status_code=404, detail="User not found")
    target.role = payload.role
    await db.commit()
    await db.refresh(target)
    # If upgrading to agent, ensure an Agent record exists for this user within the tenant
    if target.role == "agent":
        from sqlalchemy import select as _select
        res = await db.execute(_select(Agent).where(Agent.tenant_id == tenant_id, Agent.user_id == target.id))
        ag = res.scalar_one_or_none()
        if ag is None:
            ag = Agent(
                tenant_id=tenant_id,
                user_id=target.id,
                name=target.username,
                agent_code=f"a{tenant_id}-{target.id}",
                status=1,
            )
            db.add(ag)
            await db.commit()
            await db.refresh(ag)
    return UserOut(id=target.id, username=target.username, role=target.role, status=target.status)


class StatusUpdate(BaseModel):
    status: int = Field(..., ge=0, le=1)


@router.post("/users/{user_id}/status", response_model=UserOut)
async def update_user_status(
    payload: StatusUpdate,
    user_id: int = Path(..., ge=1),
    db: AsyncSession = Depends(get_db_session),
    tenant_id: int = Depends(get_tenant_id),
    _=Depends(require_roles("admin")),
) -> Any:
    res = await db.execute(
        select(User).where(User.id == user_id, User.tenant_id == tenant_id)
    )
    target = res.scalar_one_or_none()
    if target is None:
        raise HTTPException(status_code=404, detail="User not found")
    target.status = payload.status
    await db.commit()
    await db.refresh(target)
    return UserOut(id=target.id, username=target.username, role=target.role, status=target.status)
