from __future__ import annotations

from sqlalchemy import ForeignKey, Integer, String, Float, Index
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class KnowledgeTerm(Base):
    __tablename__ = "knowledge_terms"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(Integer, index=True)
    doc_id: Mapped[int] = mapped_column(ForeignKey("knowledge_docs.id", ondelete="CASCADE"))
    term: Mapped[str] = mapped_column(String(64))
    weight: Mapped[float] = mapped_column(Float)

    __table_args__ = (
        Index("ix_knowledge_terms_tenant_term", "tenant_id", "term"),
        Index("ix_knowledge_terms_doc", "doc_id"),
    )

