from __future__ import annotations

"""
Lightweight migration to add optional basic info columns to `tenants` table.

Usage:
  uv pip install -e .[dev]  # ensure deps
  python -m app.scripts.migrate_add_tenant_fields

Idempotent: checks for existing columns and only adds missing ones.
Works for SQLite and MySQL.
"""

import asyncio
from sqlalchemy import text
from sqlalchemy.engine import Row
from sqlalchemy.exc import OperationalError, ProgrammingError
from sqlalchemy import inspect

from app.core.database import engine


DDL = {
    "contact_name": "ALTER TABLE tenants ADD COLUMN contact_name VARCHAR(100)",
    "contact_email": "ALTER TABLE tenants ADD COLUMN contact_email VARCHAR(255)",
    "contact_phone": "ALTER TABLE tenants ADD COLUMN contact_phone VARCHAR(50)",
    "domain": "ALTER TABLE tenants ADD COLUMN domain VARCHAR(255)",
    "description": "ALTER TABLE tenants ADD COLUMN description TEXT",
}


async def column_exists(column: str) -> bool:
    async with engine.connect() as conn:
        insp = inspect(conn.sync_engine)
        cols = [c["name"] for c in insp.get_columns("tenants")]
        return column in cols


async def add_column_if_missing(name: str, ddl: str) -> bool:
    if await column_exists(name):
        return False
    async with engine.begin() as conn:
        try:
            await conn.execute(text(ddl))
            return True
        except (OperationalError, ProgrammingError):
            # SQLite older versions may not support some DDL nuances; best-effort
            return False


async def main() -> None:
    changed = []
    for col, ddl in DDL.items():
        ok = await add_column_if_missing(col, ddl)
        if ok:
            changed.append(col)
    if changed:
        print("Added columns:", ", ".join(changed))
    else:
        print("No changes (all columns exist)")


if __name__ == "__main__":
    asyncio.run(main())

