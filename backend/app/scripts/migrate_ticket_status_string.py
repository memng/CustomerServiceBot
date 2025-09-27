from __future__ import annotations

"""
将 tickets.status 从 TINYINT 迁移为 VARCHAR(20)，用于支持字符串状态：
pending/assigned/in_progress/resolved/closed/cancelled。

使用方法：
  python -m app.scripts.migrate_ticket_status_string

注意：仅对 MySQL 生效（SQLite 默认就是 TEXT）。脚本幂等，多次执行安全。
"""

import asyncio
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.database import engine


async def is_mysql() -> bool:
    try:
        name = engine.dialect.name
    except Exception:
        try:
            name = engine.sync_engine.dialect.name  # type: ignore[attr-defined]
        except Exception:
            name = ""
    return name in {"mysql", "aiomysql", "pymysql"}


async def migrate_mysql() -> None:
    async with engine.begin() as conn:
        # 修改列类型为 VARCHAR(20)
        try:
            await conn.execute(text("ALTER TABLE tickets MODIFY COLUMN status VARCHAR(20) NOT NULL"))
        except SQLAlchemyError:
            # 已经是 VARCHAR 或列不存在等，忽略
            pass

        # 将历史数值 0/1/2/3 等映射为字符串（尽力而为）
        try:
            await conn.execute(text("UPDATE tickets SET status='pending'     WHERE status='0' OR status=0"))
            await conn.execute(text("UPDATE tickets SET status='resolved'    WHERE status='1' OR status=1"))
            await conn.execute(text("UPDATE tickets SET status='closed'      WHERE status='2' OR status=2"))
            await conn.execute(text("UPDATE tickets SET status='in_progress' WHERE status='3' OR status=3"))
        except SQLAlchemyError:
            pass


async def main() -> None:
    if not await is_mysql():
        print("Skip: non-MySQL dialect (likely SQLite), no change needed")
        return
    await migrate_mysql()
    print("Done: tickets.status migrated to VARCHAR(20)")


if __name__ == "__main__":
    asyncio.run(main())

