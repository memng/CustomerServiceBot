from __future__ import annotations

from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException, Path, Query
from pydantic import BaseModel, Field
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db_session, require_roles
from app.models import Tenant
from app.core.security import get_password_hash
from app.models import User


router = APIRouter(prefix="/tenants", tags=["tenants"])


class TenantCreate(BaseModel):
    code: str = Field(..., min_length=1, max_length=50)
    name: str = Field(..., min_length=1, max_length=100)
    # Optional basic info
    contact_name: str | None = Field(None, max_length=100)
    contact_email: str | None = Field(None, max_length=255)
    contact_phone: str | None = Field(None, max_length=50)
    domain: str | None = Field(None, max_length=255)
    description: str | None = Field(None, max_length=1000)
    # Initial admin account for the tenant
    admin_username: str = Field(..., min_length=3, max_length=50)
    admin_password: str = Field(..., min_length=6, max_length=128)
    admin_email: str | None = Field(None, max_length=255)


class TenantUpdate(BaseModel):
    name: str | None = Field(None, max_length=100)
    status: int | None = Field(None, ge=0, le=1)
    contact_name: str | None = Field(None, max_length=100)
    contact_email: str | None = Field(None, max_length=255)
    contact_phone: str | None = Field(None, max_length=50)
    domain: str | None = Field(None, max_length=255)
    description: str | None = Field(None, max_length=1000)


class TenantOut(BaseModel):
    id: int
    code: str
    name: str
    status: int
    contact_name: str | None = None
    contact_email: str | None = None
    contact_phone: str | None = None
    domain: str | None = None
    description: str | None = None


@router.post("/", response_model=TenantOut, status_code=201)
async def create_tenant(
    payload: TenantCreate,
    db: AsyncSession = Depends(get_db_session),
    _=Depends(require_roles("superadmin")),
) -> Any:
    # unique code check
    res = await db.execute(select(Tenant).where(Tenant.code == payload.code))
    exists = res.scalar_one_or_none()
    if exists:
        raise HTTPException(status_code=400, detail="Tenant code already exists")
    t = Tenant(
        code=payload.code,
        name=payload.name,
        status=1,
        contact_name=payload.contact_name,
        contact_email=payload.contact_email,
        contact_phone=payload.contact_phone,
        domain=payload.domain,
        description=payload.description,
    )
    db.add(t)
    await db.commit()
    await db.refresh(t)

    # Create initial admin user for this tenant
    # Ensure no duplicate username/email within the tenant (should be empty fresh tenant)
    if payload.admin_username:
        # defensive: check duplicates
        res = await db.execute(
            select(User).where(User.tenant_id == t.id, User.username == payload.admin_username)
        )
        if res.scalar_one_or_none() is not None:
            raise HTTPException(status_code=400, detail="Admin username already exists in tenant")
        if payload.admin_email:
            res = await db.execute(
                select(User).where(User.tenant_id == t.id, User.email == str(payload.admin_email))
            )
            if res.scalar_one_or_none() is not None:
                raise HTTPException(status_code=400, detail="Admin email already exists in tenant")

        admin_user = User(
            tenant_id=t.id,
            username=payload.admin_username,
            email=str(payload.admin_email) if payload.admin_email else "",
            password_hash=get_password_hash(payload.admin_password),
            role="admin",
            status=1,
        )
        db.add(admin_user)
        await db.commit()

    return TenantOut(
        id=t.id,
        code=t.code,
        name=t.name,
        status=t.status,
        contact_name=t.contact_name,
        contact_email=t.contact_email,
        contact_phone=t.contact_phone,
        domain=t.domain,
        description=t.description,
    )


class PageOut(BaseModel):
    items: List[TenantOut]
    total: int


@router.get("/", response_model=PageOut)
async def list_tenants(
    q: str | None = Query(None),
    status_filter: int | None = Query(None, ge=0, le=1),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db_session),
    _=Depends(require_roles("superadmin")),
) -> Any:
    stmt = select(Tenant)
    if q:
        ql = f"%{q}%"
        from sqlalchemy import or_

        stmt = stmt.where(or_(Tenant.code.ilike(ql), Tenant.name.ilike(ql)))
    if status_filter is not None:
        stmt = stmt.where(Tenant.status == status_filter)
    res = await db.execute(stmt)
    rows = res.scalars().all()
    total = len(rows)
    start = (page - 1) * size
    items = rows[start : start + size]
    return PageOut(
        items=[
            TenantOut(
                id=t.id,
                code=t.code,
                name=t.name,
                status=t.status,
                contact_name=t.contact_name,
                contact_email=t.contact_email,
                contact_phone=t.contact_phone,
                domain=t.domain,
                description=t.description,
            )
            for t in items
        ],
        total=total,
    )


@router.get("/{tenant_id}", response_model=TenantOut)
async def get_tenant(
    tenant_id: int = Path(..., ge=1),
    db: AsyncSession = Depends(get_db_session),
    _=Depends(require_roles("superadmin")),
) -> Any:
    res = await db.execute(select(Tenant).where(Tenant.id == tenant_id))
    t = res.scalar_one_or_none()
    if not t:
        raise HTTPException(status_code=404, detail="Tenant not found")
    return TenantOut(
        id=t.id,
        code=t.code,
        name=t.name,
        status=t.status,
        contact_name=t.contact_name,
        contact_email=t.contact_email,
        contact_phone=t.contact_phone,
        domain=t.domain,
        description=t.description,
    )


@router.put("/{tenant_id}", response_model=TenantOut)
async def update_tenant(
    payload: TenantUpdate,
    tenant_id: int = Path(..., ge=1),
    db: AsyncSession = Depends(get_db_session),
    _=Depends(require_roles("superadmin")),
) -> Any:
    res = await db.execute(select(Tenant).where(Tenant.id == tenant_id))
    t = res.scalar_one_or_none()
    if not t:
        raise HTTPException(status_code=404, detail="Tenant not found")
    old_status = t.status
    if payload.name is not None:
        t.name = payload.name
    if payload.status is not None:
        t.status = payload.status
    if payload.contact_name is not None:
        t.contact_name = payload.contact_name
    if payload.contact_email is not None:
        t.contact_email = payload.contact_email
    if payload.contact_phone is not None:
        t.contact_phone = payload.contact_phone
    if payload.domain is not None:
        t.domain = payload.domain
    if payload.description is not None:
        t.description = payload.description
    await db.commit()
    await db.refresh(t)
    # When tenant status changes, sync user status accordingly
    if payload.status is not None and payload.status != old_status:
        from app.models import User  # local import to avoid cycles

        # 1 = active, 0 = disabled/pending
        await db.execute(
            update(User).where(User.tenant_id == t.id).values(status=int(t.status))
        )
        await db.commit()
    return TenantOut(
        id=t.id,
        code=t.code,
        name=t.name,
        status=t.status,
        contact_name=t.contact_name,
        contact_email=t.contact_email,
        contact_phone=t.contact_phone,
        domain=t.domain,
        description=t.description,
    )
