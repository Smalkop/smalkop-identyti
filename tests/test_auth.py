import pytest
from httpx import AsyncClient

from app.core.security import create_verification_token
from app.core.config import settings

BASE_VERIFICATION_URL = "https://Smalkop Identity"


@pytest.mark.asyncio
async def test_register(client: AsyncClient):
    payload = {
        "full_name": "Juan Pérez",
        "email": "juan@example.com",
        "cedula": "5.123.456-7",
        "ruc": "80012345-1",
        "phone": "+595981000000",
        "password": "SecurePass123!",
        "preferred_language": "es",
    }
    response = await client.post("/auth/register", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "juan@example.com"
    assert data["status"] == "pending_verification"
    assert "id" in data


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient):
    payload = {
        "full_name": "Juan Pérez",
        "email": "juan@example.com",
        "cedula": "5.123.456-7",
        "password": "SecurePass123!",
    }
    await client.post("/auth/register", json=payload)

    payload2 = {
        "full_name": "María García",
        "email": "juan@example.com",
        "cedula": "6.123.456-7",
        "password": "SecurePass123!",
    }
    response = await client.post("/auth/register", json=payload2)
    assert response.status_code == 409


@pytest.mark.asyncio
async def test_register_duplicate_cedula(client: AsyncClient):
    payload = {
        "full_name": "Juan Pérez",
        "email": "juan@example.com",
        "cedula": "5.123.456-7",
        "password": "SecurePass123!",
    }
    await client.post("/auth/register", json=payload)

    payload2 = {
        "full_name": "María García",
        "email": "maria@example.com",
        "cedula": "5.123.456-7",
        "password": "SecurePass123!",
    }
    response = await client.post("/auth/register", json=payload2)
    assert response.status_code == 409


@pytest.mark.asyncio
async def test_register_invalid_cedula(client: AsyncClient):
    payload = {
        "full_name": "Juan Pérez",
        "email": "juan@example.com",
        "cedula": "123-abc",
        "password": "SecurePass123!",
    }
    response = await client.post("/auth/register", json=payload)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_register_weak_password(client: AsyncClient):
    payload = {
        "full_name": "Juan Pérez",
        "email": "juan@example.com",
        "cedula": "5.123.456-7",
        "password": "1234",
    }
    response = await client.post("/auth/register", json=payload)
    assert response.status_code == 422


async def _register_and_verify(client: AsyncClient) -> str:
    """Register a user, verify email, return the user ID."""
    resp = await client.post(
        "/auth/register",
        json={
            "full_name": "Juan Pérez",
            "email": "juan@example.com",
            "cedula": "5.123.456-7",
            "password": "SecurePass123!",
        },
    )
    user_id = resp.json()["id"]

    token = create_verification_token(
        user_id, "email_verify", settings.VERIFICATION_TOKEN_EXPIRE_HOURS * 60
    )
    await client.post(
        "/auth/verify-email", json={"token": token}
    )
    return user_id


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient):
    await _register_and_verify(client)

    response = await client.post(
        "/auth/login",
        json={"email": "juan@example.com", "password": "SecurePass123!"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"
    assert data["expires_in"] > 0


@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient):
    await _register_and_verify(client)

    response = await client.post(
        "/auth/login",
        json={"email": "juan@example.com", "password": "WrongPassword!"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_login_nonexistent_user(client: AsyncClient):
    response = await client.post(
        "/auth/login",
        json={"email": "nonexistent@example.com", "password": "SomePass123!"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_refresh_token(client: AsyncClient):
    await _register_and_verify(client)
    login_resp = await client.post(
        "/auth/login",
        json={"email": "juan@example.com", "password": "SecurePass123!"},
    )
    refresh_token = login_resp.json()["refresh_token"]

    refresh_resp = await client.post(
        "/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert refresh_resp.status_code == 200
    data = refresh_resp.json()
    assert "access_token" in data
    assert data["expires_in"] > 0


@pytest.mark.asyncio
async def test_refresh_with_invalid_token(client: AsyncClient):
    response = await client.post(
        "/auth/refresh",
        json={"refresh_token": "invalid-token-here"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_logout(client: AsyncClient):
    await _register_and_verify(client)
    login_resp = await client.post(
        "/auth/login",
        json={"email": "juan@example.com", "password": "SecurePass123!"},
    )
    tokens = login_resp.json()
    access_token = tokens["access_token"]
    refresh_token = tokens["refresh_token"]

    logout_resp = await client.post(
        "/auth/logout",
        json={"refresh_token": refresh_token},
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert logout_resp.status_code == 200

    refresh_resp = await client.post(
        "/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert refresh_resp.status_code == 401


@pytest.mark.asyncio
async def test_get_me(client: AsyncClient):
    await _register_and_verify(client)
    login_resp = await client.post(
        "/auth/login",
        json={"email": "juan@example.com", "password": "SecurePass123!"},
    )
    access_token = login_resp.json()["access_token"]

    response = await client.get(
        "/users/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "juan@example.com"
    assert data["full_name"] == "Juan Pérez"


@pytest.mark.asyncio
async def test_forgot_and_reset_password(client: AsyncClient):
    user_id = await _register_and_verify(client)

    await client.post(
        "/auth/forgot-password",
        json={"email": "juan@example.com"},
    )

    reset_token = create_verification_token(
        user_id, "password_reset", settings.RESET_TOKEN_EXPIRE_MINUTES
    )

    resp = await client.post(
        "/auth/reset-password",
        json={"token": reset_token, "new_password": "NewSecure123!"},
    )
    assert resp.status_code == 200

    login_resp = await client.post(
        "/auth/login",
        json={"email": "juan@example.com", "password": "NewSecure123!"},
    )
    assert login_resp.status_code == 200


@pytest.mark.asyncio
async def test_verify_email(client: AsyncClient):
    resp = await client.post(
        "/auth/register",
        json={
            "full_name": "Test User",
            "email": "test@example.com",
            "cedula": "7.654.321-0",
            "password": "SecurePass123!",
        },
    )
    user_id = resp.json()["id"]
    assert resp.json()["status"] == "pending_verification"

    token = create_verification_token(
        user_id, "email_verify", settings.VERIFICATION_TOKEN_EXPIRE_HOURS * 60
    )
    verify_resp = await client.post(
        "/auth/verify-email", json={"token": token}
    )
    assert verify_resp.status_code == 200

    login_resp = await client.post(
        "/auth/login",
        json={"email": "test@example.com", "password": "SecurePass123!"},
    )
    assert login_resp.status_code == 200
