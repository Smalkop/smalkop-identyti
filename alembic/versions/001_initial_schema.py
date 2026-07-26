"""Initial schema: users, roles, permissions, sessions, audit_logs

Revision ID: 001
Revises:
Create Date: 2025-01-01 00:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # --- users ---
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("full_name", sa.String(255), nullable=False),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("cedula", sa.String(20), nullable=False, unique=True),
        sa.Column("ruc", sa.String(20), nullable=True),
        sa.Column("phone", sa.String(20), nullable=True),
        sa.Column("phone_verified", sa.Boolean(), default=False, nullable=False),
        sa.Column("email_verified", sa.Boolean(), default=False, nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column(
            "preferred_language",
            sa.Enum("es", "gn", name="language"),
            nullable=False,
            server_default="es",
        ),
        sa.Column(
            "status",
            sa.Enum("active", "suspended", "pending_verification", name="userstatus"),
            nullable=False,
            server_default="pending_verification",
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )
    op.create_index("ix_users_email", "users", ["email"])
    op.create_index("ix_users_cedula", "users", ["cedula"])

    # --- roles ---
    op.create_table(
        "roles",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(50), nullable=False, unique=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("is_system", sa.Boolean(), default=False, nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )

    # --- permissions ---
    op.create_table(
        "permissions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(100), nullable=False, unique=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )

    # --- role_permissions ---
    op.create_table(
        "role_permissions",
        sa.Column(
            "role_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("roles.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column(
            "permission_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("permissions.id", ondelete="CASCADE"),
            primary_key=True,
        ),
    )

    # --- user_roles ---
    op.create_table(
        "user_roles",
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column(
            "role_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("roles.id", ondelete="CASCADE"),
            primary_key=True,
        ),
    )

    # --- sessions ---
    op.create_table(
        "sessions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("refresh_token_hash", sa.String(255), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked", sa.Boolean(), default=False, nullable=False),
        sa.Column("device_info", postgresql.JSONB(), nullable=True),
    )
    op.create_index("ix_sessions_user_id", "sessions", ["user_id"])

    # --- audit_logs ---
    op.create_table(
        "audit_logs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("event_type", sa.String(50), nullable=False),
        sa.Column(
            "timestamp",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("ip_address", sa.String(45), nullable=True),
        sa.Column("metadata_json", postgresql.JSONB(), nullable=True),
    )
    op.create_index("ix_audit_logs_user_id", "audit_logs", ["user_id"])
    op.create_index("ix_audit_logs_event_type", "audit_logs", ["event_type"])

    # --- Seed data: permissions ---
    permissions_table = sa.table(
        "permissions",
        sa.column("id", postgresql.UUID()),
        sa.column("name", sa.String()),
        sa.column("description", sa.Text()),
    )
    op.bulk_insert(permissions_table, [
        {"id": "a1000000-0000-0000-0000-000000000001", "name": "admin.access", "description": "Full system access (admin only)"},
        {"id": "a1000000-0000-0000-0000-000000000002", "name": "users.manage", "description": "Create, read, update, deactivate users"},
        {"id": "a1000000-0000-0000-0000-000000000003", "name": "roles.manage", "description": "Create and manage roles and permissions"},
        {"id": "a1000000-0000-0000-0000-000000000004", "name": "erp.read", "description": "Read ERP data"},
        {"id": "a1000000-0000-0000-0000-000000000005", "name": "erp.write", "description": "Create and modify ERP data"},
        {"id": "a1000000-0000-0000-0000-000000000006", "name": "audit.read", "description": "Read audit logs"},
        {"id": "a1000000-0000-0000-0000-000000000007", "name": "audit.write", "description": "Write audit events"},
        {"id": "a1000000-0000-0000-0000-000000000008", "name": "monitor.read", "description": "Read monitoring data"},
        {"id": "a1000000-0000-0000-0000-000000000009", "name": "monitor.write", "description": "Configure monitoring"},
        {"id": "a1000000-0000-0000-0000-00000000000a", "name": "backup.read", "description": "Read backup status"},
        {"id": "a1000000-0000-0000-0000-00000000000b", "name": "backup.write", "description": "Execute and manage backups"},
    ])

    # --- Seed data: roles ---
    roles_table = sa.table(
        "roles",
        sa.column("id", postgresql.UUID()),
        sa.column("name", sa.String()),
        sa.column("description", sa.Text()),
        sa.column("is_system", sa.Boolean()),
    )
    op.bulk_insert(roles_table, [
        {"id": "b2000000-0000-0000-0000-000000000001", "name": "admin", "description": "System administrator with full access", "is_system": True},
        {"id": "b2000000-0000-0000-0000-000000000002", "name": "manager", "description": "Manager with operational read/write access", "is_system": True},
        {"id": "b2000000-0000-0000-0000-000000000003", "name": "operator", "description": "Operator with day-to-day ERP access", "is_system": True},
        {"id": "b2000000-0000-0000-0000-000000000004", "name": "auditor", "description": "Auditor with read-only access to logs", "is_system": True},
    ])

    # --- Seed data: role_permissions ---
    rp_table = sa.table(
        "role_permissions",
        sa.column("role_id", postgresql.UUID()),
        sa.column("permission_id", postgresql.UUID()),
    )
    op.bulk_insert(rp_table, [
        # admin -> all permissions
        {"role_id": "b2000000-0000-0000-0000-000000000001", "permission_id": "a1000000-0000-0000-0000-000000000001"},
        {"role_id": "b2000000-0000-0000-0000-000000000001", "permission_id": "a1000000-0000-0000-0000-000000000002"},
        {"role_id": "b2000000-0000-0000-0000-000000000001", "permission_id": "a1000000-0000-0000-0000-000000000003"},
        {"role_id": "b2000000-0000-0000-0000-000000000001", "permission_id": "a1000000-0000-0000-0000-000000000004"},
        {"role_id": "b2000000-0000-0000-0000-000000000001", "permission_id": "a1000000-0000-0000-0000-000000000005"},
        {"role_id": "b2000000-0000-0000-0000-000000000001", "permission_id": "a1000000-0000-0000-0000-000000000006"},
        {"role_id": "b2000000-0000-0000-0000-000000000001", "permission_id": "a1000000-0000-0000-0000-000000000007"},
        {"role_id": "b2000000-0000-0000-0000-000000000001", "permission_id": "a1000000-0000-0000-0000-000000000008"},
        {"role_id": "b2000000-0000-0000-0000-000000000001", "permission_id": "a1000000-0000-0000-0000-000000000009"},
        {"role_id": "b2000000-0000-0000-0000-000000000001", "permission_id": "a1000000-0000-0000-0000-00000000000a"},
        {"role_id": "b2000000-0000-0000-0000-000000000001", "permission_id": "a1000000-0000-0000-0000-00000000000b"},
        # manager
        {"role_id": "b2000000-0000-0000-0000-000000000002", "permission_id": "a1000000-0000-0000-0000-000000000004"},
        {"role_id": "b2000000-0000-0000-0000-000000000002", "permission_id": "a1000000-0000-0000-0000-000000000005"},
        {"role_id": "b2000000-0000-0000-0000-000000000002", "permission_id": "a1000000-0000-0000-0000-000000000006"},
        {"role_id": "b2000000-0000-0000-0000-000000000002", "permission_id": "a1000000-0000-0000-0000-000000000008"},
        {"role_id": "b2000000-0000-0000-0000-000000000002", "permission_id": "a1000000-0000-0000-0000-00000000000a"},
        # operator
        {"role_id": "b2000000-0000-0000-0000-000000000003", "permission_id": "a1000000-0000-0000-0000-000000000004"},
        {"role_id": "b2000000-0000-0000-0000-000000000003", "permission_id": "a1000000-0000-0000-0000-000000000005"},
        # auditor
        {"role_id": "b2000000-0000-0000-0000-000000000004", "permission_id": "a1000000-0000-0000-0000-000000000006"},
    ])


def downgrade() -> None:
    op.drop_table("audit_logs")
    op.drop_table("sessions")
    op.drop_table("user_roles")
    op.drop_table("role_permissions")
    op.drop_table("permissions")
    op.drop_table("roles")
    op.drop_table("users")

    op.execute("DROP TYPE IF EXISTS userstatus")
    op.execute("DROP TYPE IF EXISTS language")
