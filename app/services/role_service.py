import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.role import Permission, Role, RolePermission


async def get_roles(session: AsyncSession) -> list[Role]:
    result = await session.execute(
        select(Role).options(selectinload(Role.permissions))
    )
    return list(result.scalars().all())


async def get_permissions(session: AsyncSession) -> list[Permission]:
    result = await session.execute(select(Permission))
    return list(result.scalars().all())


async def create_role(
    session: AsyncSession,
    name: str,
    description: str | None = None,
    permission_ids: list[uuid.UUID] | None = None,
) -> Role:
    existing = await session.execute(select(Role).where(Role.name == name))
    if existing.first():
        raise ValueError(f"El rol '{name}' ya existe")

    role = Role(name=name, description=description)

    if permission_ids:
        result = await session.execute(
            select(Permission).where(Permission.id.in_(permission_ids))
        )
        role.permissions = list(result.scalars().all())

    session.add(role)
    await session.flush()
    return role


async def update_role(
    session: AsyncSession,
    role_id: uuid.UUID,
    name: str | None = None,
    description: str | None = None,
    permission_ids: list[uuid.UUID] | None = None,
) -> Role | None:
    result = await session.execute(
        select(Role)
        .where(Role.id == role_id)
        .options(selectinload(Role.permissions))
    )
    role = result.scalar_one_or_none()
    if not role:
        return None

    if role.is_system:
        raise ValueError("No se puede modificar un rol del sistema")

    if name is not None:
        role.name = name
    if description is not None:
        role.description = description
    if permission_ids is not None:
        perm_result = await session.execute(
            select(Permission).where(Permission.id.in_(permission_ids))
        )
        role.permissions = list(perm_result.scalars().all())

    return role


async def get_user_permissions(
    session: AsyncSession, user_id: uuid.UUID
) -> list[Permission]:
    result = await session.execute(
        select(Role)
        .join(RolePermission)
        .join(Permission)
        .where(Role.users.any(id=user_id))
        .options(selectinload(Role.permissions))
    )
    roles = result.scalars().all()
    seen: set[str] = set()
    permissions: list[Permission] = []
    for role in roles:
        for perm in role.permissions:
            if perm.name not in seen:
                seen.add(perm.name)
                permissions.append(perm)
    return permissions


async def get_user_role_names(
    session: AsyncSession, user_id: uuid.UUID
) -> list[str]:
    result = await session.execute(
        select(Role).where(Role.users.any(id=user_id))
    )
    return [r.name for r in result.scalars().all()]


async def get_user_permission_names(
    session: AsyncSession, user_id: uuid.UUID
) -> list[str]:
    result = await session.execute(
        select(Permission)
        .join(RolePermission)
        .join(Role)
        .where(Role.users.any(id=user_id))
    )
    seen: set[str] = set()
    names: list[str] = []
    for perm in result.scalars().all():
        if perm.name not in seen:
            seen.add(perm.name)
            names.append(perm.name)
    return names
