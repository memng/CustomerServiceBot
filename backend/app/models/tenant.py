from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Tenant(Base):
    __tablename__ = "tenants"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(100))
    status: Mapped[int] = mapped_column(Integer, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Optional basic info fields (added via lightweight migration script)
    contact_name: Mapped[str | None] = mapped_column(String(100), default=None, nullable=True)
    contact_email: Mapped[str | None] = mapped_column(String(255), default=None, nullable=True)
    contact_phone: Mapped[str | None] = mapped_column(String(50), default=None, nullable=True)
    domain: Mapped[str | None] = mapped_column(String(255), default=None, nullable=True)
    description: Mapped[str | None] = mapped_column(Text, default=None, nullable=True)

    users = relationship("User", back_populates="tenant", cascade="all, delete-orphan")

    def __repr__(self) -> str:  # pragma: no cover - debug helper
        return f"Tenant(id={self.id!r}, code={self.code!r})"
