from __future__ import annotations

import os
from pathlib import Path
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.core.config import get_settings


class Base(DeclarativeBase):
    pass


def _compute_db_url() -> str:
    settings = get_settings()
    if settings.database_url:
        url = settings.database_url
        # normalize to async driver if mysql+pymysql provided
        if url.startswith("mysql+") and "+aiomysql" not in url:
            url = url.replace("mysql+pymysql", "mysql+aiomysql")
        return url

    # Fallback to local SQLite for development
    data_dir = Path("backend/data")
    data_dir.mkdir(parents=True, exist_ok=True)
    return f"sqlite+aiosqlite:///{(data_dir / 'dev.db').as_posix()}"


DATABASE_URL = _compute_db_url()

engine = create_async_engine(
    DATABASE_URL,
    echo=get_settings().debug,
    pool_pre_ping=True,
)

AsyncSessionLocal: async_sessionmaker[AsyncSession] = async_sessionmaker(
    engine, expire_on_commit=False
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session


async def init_models() -> None:
    """Create database tables if they do not exist."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def shutdown_db() -> None:
    """Close database engine when application shuts down."""
    try:
        await engine.dispose()
    except Exception:
        # On Windows/CTRL+C or when the DB connection is already closed by server,
        # disposing pooled connections may raise ConnectionResetError from the driver.
        # Swallow it during shutdown to avoid noisy tracebacks.
        pass
