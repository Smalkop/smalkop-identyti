import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.role import Role
from app.models.user import User


async def get_user_by_id(session: AsyncSession, user_id: uuid.UUID) -> User | None:
    result = await session.execute(
        select(User)
        .where(User.id == user_id)
        .options(selectinload(User.roles))
    )
    return result.scalar_one_or_none()


async def get_user_by_email(session: AsyncSession, email: str) -> User | None:
    result = await session.execute(
        select(User)
        .where(User.email == email)
        .options(selectinload(User.roles))
    )
    return result.scalar_one_or_none()


async def get_users(
    session: AsyncSession,
    skip: int = 0,
    limit: int = 50,
    status: str | None = None,
    search: str | None = None,
) -> tuple[list[User], int]:
    query = select(User).options(selectinload(User.roles))
    count_query = select(User)

    if status:
        query = query.where(User.status == status)
        count_query = count_query.where(User.status == status)

    if search:
        pattern = f"%{search}%"
        query = query.where(
            (User.full_name.ilike(pattern))
            | (User.email.ilike(pattern))
            | (User.cedula.ilike(pattern))
        )
        count_query = count_query.where(
            (User.full_name.ilike(pattern))
            | (User.email.ilike(pattern))
            | (User.cedula.ilike(pattern))
        )

    result = await session.execute(count_query)
    total = len(result.scalars().all())

    query = query.offset(skip).limit(limit)
    result = await session.execute(query)
    users = list(result.scalars().all())

    return users, total


async def update_user(
    session: AsyncSession,
    user_id: uuid.UUID,
    data: dict,
) -> User | None:
    result = await session.execute(
        select(User)
        .where(User.id == user_id)
        .options(selectinload(User.roles))
    )
    user = result.scalar_one_or_none()
    if not user:
        return None

    role_ids = data.pop("role_ids", None)

    for key, value in data.items():
        if value is not None and hasattr(user, key):
            setattr(user, key, value)

    if role_ids is not None:
        result = await session.execute(
            select(Role).where(Role.id.in_(role_ids))
        )
        user.roles = list(result.scalars().all())

    return user


async def change_password(
    session: AsyncSession,
    user_id: uuid.UUID,
    current_password: str,
    new_password: str,
) -> None:
    from app.core.security import hash_password, verify_password

    result = await session.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise ValueError("Usuario no encontrado")

    if not verify_password(current_password, user.password_hash):
        raise ValueError("Contraseña actual incorrecta")

    user.password_hash = hash_password(new_password)
