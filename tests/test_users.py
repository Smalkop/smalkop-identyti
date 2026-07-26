import uuid

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.role import Role
from app.models.user import User, UserRole, UserStatus


async def _create_admin_user(
    client: AsyncClient, db_session: AsyncSession
) -> str:
    resp = await client.post(
        "/auth/register",
        json={
            "full_name": "Admin User",
            "email": "admin@example.com",
            "cedula": "1.234.567-8",
            "password": "AdminPass123!",
        },
    )
    user_id = uuid.UUID(resp.json()["id"])

    result = await db_session.execute(
        select(Role).where(Role.name == "admin")
    )
    admin_role = result.scalar_one()

    db_session.add(UserRole(user_id=user_id, role_id=admin_role.id))

    result = await db_session.execute(
        select(User)
        .where(User.id == user_id)
        .options(selectinload(User.roles))
    )
    user = result.scalar_one()
    user.status = UserStatus.active
    user.email_verified = True
    await db_session.commit()

    login_resp = await client.post(
        "/auth/login",
        json={"email": "admin@example.com", "password": "AdminPass123!"},
    )
    return login_resp.json()["access_token"]


@pytest.mark.asyncio
async def test_list_users_requires_auth(client: AsyncClient):
    response = await client.get("/users")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_health(client: AsyncClient):
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


@pytest.mark.asyncio
async def test_list_users_as_admin(
    client: AsyncClient, db_session: AsyncSession
):
    token = await _create_admin_user(client, db_session)

    response = await client.get(
        "/users",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
