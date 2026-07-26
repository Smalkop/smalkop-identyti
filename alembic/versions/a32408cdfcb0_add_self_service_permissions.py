from uuid import uuid4

from alembic import op
import sqlalchemy as sa


revision: str = 'a32408cdfcb0'
down_revision: str = '001'
branch_labels = None
depends_on = None


NEW_PERMISSIONS = [
    ("self.profile", "View and edit own profile"),
    ("self.sessions", "Manage own sessions"),
    ("self.password", "Change own password"),
    ("audit.export", "Export audit logs"),
]

ROLE_PERMISSION_MAP = {
    "admin": ["self.profile", "self.sessions", "self.password", "audit.export"],
    "manager": ["self.profile", "self.sessions", "self.password", "audit.export"],
    "operator": ["self.profile", "self.sessions", "self.password"],
    "auditor": ["self.profile", "self.sessions"],
}


def upgrade() -> None:
    conn = op.get_bind()
    meta = sa.MetaData()
    meta.reflect(only=("permissions", "roles", "role_permissions"), bind=conn)
    perm_t = meta.tables["permissions"]
    role_t = meta.tables["roles"]
    rp_t = meta.tables["role_permissions"]

    for name, desc in NEW_PERMISSIONS:
        existing = conn.execute(
            sa.select(perm_t).where(perm_t.c.name == name)
        ).fetchone()
        if not existing:
            conn.execute(
                perm_t.insert().values(id=str(uuid4()), name=name, description=desc)
            )

    for role_name, perm_names in ROLE_PERMISSION_MAP.items():
        role_row = conn.execute(
            sa.select(role_t).where(role_t.c.name == role_name)
        ).fetchone()
        if not role_row:
            continue

        existing_perm_ids = {
            r[0] for r in conn.execute(
                sa.select(rp_t.c.permission_id).where(rp_t.c.role_id == role_row.id)
            ).fetchall()
        }

        for perm_name in perm_names:
            perm_row = conn.execute(
                sa.select(perm_t).where(perm_t.c.name == perm_name)
            ).fetchone()
            if perm_row and perm_row.id not in existing_perm_ids:
                conn.execute(
                    rp_t.insert().values(
                        role_id=role_row.id,
                        permission_id=perm_row.id,
                    )
                )


def downgrade() -> None:
    conn = op.get_bind()
    meta = sa.MetaData()
    meta.reflect(only=("permissions", "role_permissions"), bind=conn)
    perm_t = meta.tables["permissions"]
    rp_t = meta.tables["role_permissions"]

    perm_names = [p[0] for p in NEW_PERMISSIONS]
    perm_rows = conn.execute(
        sa.select(perm_t).where(perm_t.c.name.in_(perm_names))
    ).fetchall()

    for row in perm_rows:
        conn.execute(rp_t.delete().where(rp_t.c.permission_id == row.id))
        conn.execute(perm_t.delete().where(perm_t.c.id == row.id))
