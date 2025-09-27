from __future__ import annotations

import asyncio

from sqlalchemy import select

from app.core.database import AsyncSessionLocal, init_models
from app.models import Tenant, User
from app.core.security import get_password_hash


async def main() -> None:
    await init_models()
    async with AsyncSessionLocal() as session:
        # Ensure system tenant and root superadmin exist
        res = await session.execute(select(Tenant).where(Tenant.code == "system"))
        sys_tenant = res.scalar_one_or_none()
        if sys_tenant is None:
            sys_tenant = Tenant(code="system", name="System", status=1)
            session.add(sys_tenant)
            await session.commit()
            await session.refresh(sys_tenant)

        res = await session.execute(
            select(User).where(User.tenant_id == sys_tenant.id, User.username == "root")
        )
        root = res.scalar_one_or_none()
        if root is None:
            root = User(
                tenant_id=sys_tenant.id,
                username="root",
                email="root@example.com",
                password_hash=get_password_hash("root"),
                role="superadmin",
                status=1,
            )
            session.add(root)
            await session.commit()
            await session.refresh(root)

        # Ensure demo tenant and user exist
        res = await session.execute(select(Tenant).where(Tenant.code == "demo"))
        tenant = res.scalar_one_or_none()
        if tenant is None:
            tenant = Tenant(code="demo", name="Demo Tenant", status=1)
            session.add(tenant)
            await session.commit()
            await session.refresh(tenant)

        res = await session.execute(
            select(User).where(User.tenant_id == tenant.id, User.username == "demo")
        )
        user = res.scalar_one_or_none()
        if user is None:
            user = User(
                tenant_id=tenant.id,
                username="demo",
                email="demo@example.com",
                password_hash=get_password_hash("demo"),
                role="admin",
                status=1,
            )
            session.add(user)
            await session.commit()
            await session.refresh(user)

        print(
            f"Initialized system tenant id={sys_tenant.id} code=system; superadmin username=root password=root\n"
            f"Initialized tenant id={tenant.id} code={tenant.code}; demo user username=demo password=demo"
        )


if __name__ == "__main__":
    asyncio.run(main())
