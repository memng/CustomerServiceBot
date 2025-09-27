from __future__ import annotations

from pydantic import BaseModel, Field, EmailStr


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)
    tenant_id: int | None = None
    tenant_code: str | None = None


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserInfo(BaseModel):
    id: int
    username: str
    tenant_id: int
    role: str


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=1)
    email: EmailStr
    password: str = Field(..., min_length=1)
    code: str = Field(..., min_length=4)
    tenant_id: int | None = None
    tenant_code: str | None = None


class ChangePasswordRequest(BaseModel):
    old_password: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=1)


class SendRegisterCodeRequest(BaseModel):
    email: EmailStr
    tenant_id: int | None = None
    tenant_code: str | None = None


# Tenant self-registration (requires super admin approval)
class TenantRegisterCodeRequest(BaseModel):
    email: EmailStr


class TenantRegisterRequest(BaseModel):
    tenant_name: str = Field(..., min_length=1, max_length=100)
    username: str = Field(..., min_length=1)
    email: EmailStr
    password: str = Field(..., min_length=1)
    code: str = Field(..., min_length=4)
