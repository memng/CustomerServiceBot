from __future__ import annotations

from datetime import datetime
from pydantic import BaseModel


class ConversationCreate(BaseModel):
    title: str | None = None


class ConversationOut(BaseModel):
    id: int
    session_id: str
    title: str | None
    status: str
    created_at: datetime


class MessageCreate(BaseModel):
    content: str


class MessageOut(BaseModel):
    id: int
    sender_type: str
    content: str
    created_at: datetime

