import os

os.environ["RATE_LIMIT_LOGIN_PER_MINUTE"] = "1000"
os.environ["RATE_LIMIT_FORGOT_PASSWORD_PER_MINUTE"] = "1000"
os.environ["DEBUG"] = "false"

from collections.abc import AsyncGenerator
from typing import Any

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import NullPool, create_engine, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import settings
from app.db.engine import Base, get_db
from app.main import create_app

sync_engine = create_engine(settings.sync_database_url, echo=False)


def _init_db():
    Base.metadata.drop_all(sync_engine)
    Base.metadata.create_all(sync_engine)
    with sync_engine.begin() as conn:
        from app.db.seed import SEED_PERMISSIONS, SEED_ROLES
        import uuid

        perm_ids = {}
        for name, desc in SEED_PERMISSIONS:
            pid = uuid.uuid4()
            conn.execute(
                text("INSERT INTO permissions (id, name, description) VALUES (:id, :name, :desc)"),
                {"id": pid, "name": name, "desc": desc},
            )
            perm_ids[name] = pid

        role_ids = {}
        for role_name, role_data in SEED_ROLES.items():
            rid = uuid.uuid4()
            conn.execute(
                text("INSERT INTO roles (id, name, description, is_system) VALUES (:id, :name, :desc, :sys)"),
                {"id": rid, "name": role_name, "desc": role_data["description"], "sys": True},
            )
            role_ids[role_name] = rid

        for role_name, role_data in SEED_ROLES.items():
            for perm_name in role_data["permissions"]:
                conn.execute(
                    text("INSERT INTO role_permissions (role_id, permission_id) VALUES (:rid, :pid)"),
                    {"rid": role_ids[role_name], "pid": perm_ids[perm_name]},
                )


_init_db()


@pytest.fixture(autouse=True)
def clean_db():
    with sync_engine.begin() as conn:
        for table in reversed(Base.metadata.sorted_tables):
            conn.execute(table.delete())
    _init_db()


@pytest_asyncio.fixture
async def client() -> AsyncGenerator[AsyncClient, Any]:
    async_engine = create_async_engine(settings.DATABASE_URL, echo=False, poolclass=NullPool)

    async def _get_db() -> AsyncGenerator[AsyncSession]:
        session_factory = async_sessionmaker(async_engine, class_=AsyncSession, expire_on_commit=False)
        async with session_factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    app = create_app()
    app.dependency_overrides[get_db] = _get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    await async_engine.dispose()


@pytest_asyncio.fixture
async def db_session() -> AsyncGenerator[AsyncSession, Any]:
    async_engine = create_async_engine(settings.DATABASE_URL, echo=False, poolclass=NullPool)
    session_factory = async_sessionmaker(async_engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        yield session
        await session.rollback()
    await async_engine.dispose()
