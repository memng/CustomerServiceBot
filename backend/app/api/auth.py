from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, get_password_hash, verify_password
from app.models import Tenant, User
from app.api.deps import get_db_session, get_current_user
from app.schemas.auth import (
    LoginRequest,
    Token,
    UserInfo,
    RegisterRequest,
    ChangePasswordRequest,
    SendRegisterCodeRequest,
    TenantRegisterCodeRequest,
    TenantRegisterRequest,
)
from app.core.cache import get_cache
from app.core.config import get_settings
from app.core.email import send_email
import random
import re


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=Token)
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db_session)) -> Any:
    # Resolve tenant
    tenant: Tenant | None = None
    if payload.tenant_code is not None:
        res = await db.execute(select(Tenant).where(Tenant.code == payload.tenant_code))
        tenant = res.scalar_one_or_none()
    elif payload.tenant_id is not None:
        res = await db.execute(select(Tenant).where(Tenant.id == payload.tenant_id))
        tenant = res.scalar_one_or_none()
    else:
        # default to a demo tenant for MVP (dev only).
        # Note: Login will still be gated on tenant/user status.
        res = await db.execute(select(Tenant).where(Tenant.code == "demo"))
        tenant = res.scalar_one_or_none()
        if tenant is None:
            tenant = Tenant(code="demo", name="Demo Tenant", status=1)
            db.add(tenant)
            await db.commit()
            await db.refresh(tenant)

    if tenant is None:
        raise HTTPException(status_code=404, detail="Tenant not found")

    # Find user (do not auto-create)
    res = await db.execute(
        select(User).where(User.tenant_id == tenant.id, User.username == payload.username)
    )
    user = res.scalar_one_or_none()

    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    if not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    # Approval gate: tenant and user must be active (status=1)
    if getattr(tenant, "status", 0) != 1:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Tenant pending approval or disabled")
    if getattr(user, "status", 0) != 1:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User pending approval or disabled")

    token = create_access_token(
        {"uid": user.id, "username": user.username, "tid": tenant.id, "role": user.role}
    )
    return Token(access_token=token)


@router.get("/me", response_model=UserInfo)
async def me(current_user=Depends(get_current_user)) -> Any:  # type: ignore[no-untyped-def]
    return UserInfo(
        id=current_user["uid"],
        username=current_user["username"],
        tenant_id=current_user["tid"],
        role=current_user.get("role", "user"),
    )


@router.post("/register/send-code")
async def send_register_code(payload: SendRegisterCodeRequest, db: AsyncSession = Depends(get_db_session)) -> Any:
    # Resolve or create tenant (same behavior as login's demo fallback)
    tenant: Tenant | None = None
    if payload.tenant_code is not None:
        res = await db.execute(select(Tenant).where(Tenant.code == payload.tenant_code))
        tenant = res.scalar_one_or_none()
    elif payload.tenant_id is not None:
        res = await db.execute(select(Tenant).where(Tenant.id == payload.tenant_id))
        tenant = res.scalar_one_or_none()
    else:
        res = await db.execute(select(Tenant).where(Tenant.code == "demo"))
        tenant = res.scalar_one_or_none()
        if tenant is None:
            tenant = Tenant(code="demo", name="Demo Tenant", status=1)
            db.add(tenant)
            await db.commit()
            await db.refresh(tenant)

    if tenant is None:
        raise HTTPException(status_code=404, detail="Tenant not found")

    # Generate and cache a 6-digit code
    code = f"{random.randint(100000, 999999)}"
    cache = get_cache()
    key = f"reg_code:{tenant.id}:{payload.email.lower()}"
    ttl = get_settings().register_code_ttl
    await cache.set(key, code, expire=ttl)

    # Send email
    subject = "Your verification code"
    body = f"Your verification code is: {code}\nIt expires in {ttl // 60} minutes."
    await send_email(payload.email, subject, body)

    return {"message": "Verification code sent"}


@router.post("/register", status_code=201)
async def register(payload: RegisterRequest, db: AsyncSession = Depends(get_db_session)) -> Any:
    # Resolve or create tenant (same behavior as login's demo fallback)
    tenant: Tenant | None = None
    if payload.tenant_code is not None:
        res = await db.execute(select(Tenant).where(Tenant.code == payload.tenant_code))
        tenant = res.scalar_one_or_none()
    elif payload.tenant_id is not None:
        res = await db.execute(select(Tenant).where(Tenant.id == payload.tenant_id))
        tenant = res.scalar_one_or_none()
    else:
        res = await db.execute(select(Tenant).where(Tenant.code == "demo"))
        tenant = res.scalar_one_or_none()
        if tenant is None:
            tenant = Tenant(code="demo", name="Demo Tenant", status=1)
            db.add(tenant)
            await db.commit()
            await db.refresh(tenant)

    if tenant is None:
        raise HTTPException(status_code=404, detail="Tenant not found")

    # Validate verification code
    cache = get_cache()
    key = f"reg_code:{tenant.id}:{payload.email.lower()}"
    cached_code = await cache.get(key)
    if not cached_code or cached_code != payload.code:
        raise HTTPException(status_code=400, detail="Invalid or expired verification code")

    # Prevent duplicate username/email within the same tenant
    res = await db.execute(select(User).where(User.tenant_id == tenant.id, User.username == payload.username))
    exists = res.scalar_one_or_none()
    if exists:
        raise HTTPException(status_code=400, detail="User already exists")
    res = await db.execute(select(User).where(User.tenant_id == tenant.id, User.email == payload.email))
    exists_email = res.scalar_one_or_none()
    if exists_email:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        tenant_id=tenant.id,
        username=payload.username,
        email=str(payload.email),
        password_hash=get_password_hash(payload.password),
        role="user",
        status=0,  # pending approval by tenant admin
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    # Invalidate used code
    await cache.delete(key)

    return {"message": "Registration submitted. Await tenant admin approval.", "status": "pending"}


def _slugify(value: str) -> str:
    v = value.strip().lower()
    # Replace non-alphanumeric with hyphen
    v = re.sub(r"[^a-z0-9]+", "-", v)
    v = re.sub(r"-+", "-", v).strip("-")
    return v or "tenant"


@router.post("/tenant/register/send-code")
async def tenant_send_register_code(payload: TenantRegisterCodeRequest) -> Any:
    code = f"{random.randint(100000, 999999)}"
    cache = get_cache()
    key = f"tenant_reg_code:{payload.email.lower()}"
    ttl = get_settings().register_code_ttl
    await cache.set(key, code, expire=ttl)

    subject = "Tenant registration verification code"
    body = f"Your tenant registration code is: {code}\nIt expires in {ttl // 60} minutes."
    await send_email(str(payload.email), subject, body)
    return {"message": "Verification code sent"}


@router.post("/tenant/register", status_code=201)
async def tenant_register(payload: TenantRegisterRequest, db: AsyncSession = Depends(get_db_session)) -> Any:
    # Validate verification code
    cache = get_cache()
    key = f"tenant_reg_code:{payload.email.lower()}"
    cached_code = await cache.get(key)
    if not cached_code or cached_code != payload.code:
        raise HTTPException(status_code=400, detail="Invalid or expired verification code")

    # Create tenant in pending status
    base_code = _slugify(payload.tenant_name)
    code = base_code
    # ensure uniqueness by suffixing
    for i in range(0, 50):
        res = await db.execute(select(Tenant).where(Tenant.code == code))
        exists = res.scalar_one_or_none()
        if not exists:
            break
        code = f"{base_code}-{i+1}"
    else:
        # fallback to random suffix
        code = f"{base_code}-{random.randint(1000,9999)}"

    tenant = Tenant(code=code, name=payload.tenant_name, status=0)
    db.add(tenant)
    await db.commit()
    await db.refresh(tenant)

    # Create initial tenant admin user in pending status
    # Ensure username uniqueness within the tenant just created
    user = User(
        tenant_id=tenant.id,
        username=payload.username,
        email=str(payload.email),
        password_hash=get_password_hash(payload.password),
        role="admin",
        status=0,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    # Invalidate used code
    await cache.delete(key)

    return {
        "message": "Registration submitted. Awaiting super admin approval.",
        "tenant_id": tenant.id,
        "tenant_code": tenant.code,
        "status": "pending",
    }


@router.post("/change-password")
async def change_password(
    payload: ChangePasswordRequest,
    db: AsyncSession = Depends(get_db_session),
    current_user=Depends(get_current_user),
) -> Any:
    res = await db.execute(select(User).where(User.id == current_user["uid"]))
    user = res.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    if not verify_password(payload.old_password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Old password incorrect")
    user.password_hash = get_password_hash(payload.new_password)
    await db.commit()
    return {"message": "Password changed"}


@router.post("/logout")
async def logout(_=Depends(get_current_user)) -> Any:  # type: ignore[no-untyped-def]
    # JWT is stateless; nothing to revoke without a token store. Provide aok.
    return {"message": "Logged out"}


@router.post("/refresh", response_model=Token)
async def refresh(current_user=Depends(get_current_user)) -> Any:  # type: ignore[no-untyped-def]
    # Issue a new access token based on current valid token
    token = create_access_token(
        {"uid": current_user["uid"], "username": current_user["username"], "tid": current_user["tid"], "role": current_user.get("role", "user")}
    )
    return Token(access_token=token)
