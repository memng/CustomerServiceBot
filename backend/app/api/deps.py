from __future__ import annotations

from typing import Annotated, Dict, AsyncGenerator

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import decode_token


oauth2_scheme = HTTPBearer(auto_error=False)


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    # Yield the session so FastAPI can properly handle teardown
    async for session in get_db():
        yield session


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(oauth2_scheme)]
) -> Dict:
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    try:
        payload = decode_token(credentials.credentials)
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    required = ("uid", "username", "tid")
    if not all(k in payload for k in required):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Malformed token")
    return payload


def get_tenant_id(request: Request, user: Dict = Depends(get_current_user)) -> int:
    # request header has higher priority to allow admin acting across tenants if needed
    if request.state.tenant_id:
        try:
            return int(request.state.tenant_id)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid X-Tenant-ID header")
    return int(user["tid"])  # from token


def require_roles(*roles: str):
    async def _check(user: Dict = Depends(get_current_user)) -> Dict:
        role = user.get("role", "user")
        # superadmin can access everything
        if role != "superadmin" and role not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
        return user

    return _check
