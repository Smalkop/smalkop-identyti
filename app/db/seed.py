import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import hash_password
from app.models.role import Permission, Role
from app.models.user import User, UserRole, UserStatus

SEED_PERMISSIONS = [
    ("admin.access", "Full system access (admin only)"),
    ("users.manage", "Create, read, update, deactivate users"),
    ("roles.manage", "Create and manage roles and permissions"),
    ("erp.read", "Read ERP data"),
    ("erp.write", "Create and modify ERP data"),
    ("audit.read", "Read audit logs"),
    ("audit.write", "Write audit events"),
    ("monitor.read", "Read monitoring data"),
    ("monitor.write", "Configure monitoring"),
    ("backup.read", "Read backup status"),
    ("backup.write", "Execute and manage backups"),
    ("self.profile", "View and edit own profile"),
    ("self.sessions", "Manage own sessions"),
    ("self.password", "Change own password"),
    ("audit.export", "Export audit logs"),
]

SEED_ROLES: dict[str, dict] = {
    "admin": {
        "description": "System administrator with full access",
        "permissions": [p[0] for p in SEED_PERMISSIONS],
    },
    "manager": {
        "description": "Manager with operational read/write access",
        "permissions": [
            "erp.read",
            "erp.write",
            "audit.read",
            "monitor.read",
            "backup.read",
            "self.profile",
            "self.sessions",
            "self.password",
            "audit.export",
        ],
    },
    "operator": {
        "description": "Operator with day-to-day ERP access",
        "permissions": [
            "erp.read",
            "erp.write",
            "self.profile",
            "self.sessions",
            "self.password",
        ],
    },
    "auditor": {
        "description": "Auditor with read-only access to logs",
        "permissions": [
            "audit.read",
            "self.profile",
            "self.sessions",
        ],
    },
}


async def seed_roles_and_permissions(session: AsyncSession) -> None:
    result = await session.execute(select(Permission))
    existing_perms = {p.name: p for p in result.scalars().all()}

    result = await session.execute(select(Role))
    existing_roles = {r.name: r for r in result.scalars().all()}

    from app.models.role import RolePermission

    perm_objects: dict[str, Permission] = dict(existing_perms)

    for name, desc in SEED_PERMISSIONS:
        if name not in perm_objects:
            perm = Permission(id=uuid.uuid4(), name=name, description=desc)
            session.add(perm)
            perm_objects[name] = perm

    if existing_perms and existing_roles:
        for role_name, role_data in SEED_ROLES.items():
            role = existing_roles.get(role_name)
            if not role:
                continue

            existing_rp = await session.execute(
                select(RolePermission.permission_id).where(
                    RolePermission.role_id == role.id
                )
            )
            current_ids = {r[0] for r in existing_rp.fetchall()}
            desired_names = set(role_data["permissions"])
            for p_name in desired_names:
                perm = perm_objects.get(p_name)
                if perm and perm.id not in current_ids:
                    session.add(
                        RolePermission(
                            role_id=role.id,
                            permission_id=perm.id,
                        )
                    )
    else:
        await session.flush()
        for role_name, role_data in SEED_ROLES.items():
            if role_name in existing_roles:
                continue
            role = Role(
                id=uuid.uuid4(),
                name=role_name,
                description=role_data["description"],
                is_system=True,
            )
            role.permissions = [
                perm_objects[p_name] for p_name in role_data["permissions"]
            ]
            session.add(role)

    await session.commit()

    await seed_admin_user(session)


async def seed_admin_user(session: AsyncSession) -> None:
    result = await session.execute(
        select(User).where(User.email == settings.ADMIN_EMAIL)
    )
    if result.first():
        return

    result = await session.execute(
        select(Role).where(Role.name == "admin")
    )
    admin_role = result.scalar_one_or_none()
    if not admin_role:
        return

    user = User(
        id=uuid.uuid4(),
        full_name=settings.ADMIN_FULL_NAME,
        email=settings.ADMIN_EMAIL,
        cedula="0",
        password_hash=hash_password(settings.ADMIN_PASSWORD),
        status=UserStatus.active,
        email_verified=True,
    )
    session.add(user)
    await session.flush()

    session.add(UserRole(user_id=user.id, role_id=admin_role.id))
    await session.commit()
