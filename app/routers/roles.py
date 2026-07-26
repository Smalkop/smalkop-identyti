import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user, require_permission
from app.db.engine import get_db
from app.models.user import User
from app.schemas.role import PermissionRead, RoleCreate, RoleRead, RoleUpdate
from app.services import role_service

router = APIRouter(prefix="/roles", tags=["roles"])


@router.get("")
async def list_roles(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    roles = await role_service.get_roles(db)
    return [RoleRead.model_validate(r) for r in roles]


@router.get("/permissions")
async def list_permissions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    permissions = await role_service.get_permissions(db)
    return [PermissionRead.model_validate(p) for p in permissions]


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_role(
    data: RoleCreate,
    current_user: User = Depends(require_permission("roles.manage")),
    db: AsyncSession = Depends(get_db),
):
    try:
        role = await role_service.create_role(
            db,
            name=data.name,
            description=data.description,
            permission_ids=data.permission_ids,
        )
    except ValueError as e:
        raise HTTPException(status.HTTP_409_CONFLICT, str(e))

    return RoleRead.model_validate(role)


@router.patch("/{role_id}")
async def update_role(
    role_id: uuid.UUID,
    data: RoleUpdate,
    current_user: User = Depends(require_permission("roles.manage")),
    db: AsyncSession = Depends(get_db),
):
    try:
        role = await role_service.update_role(
            db,
            role_id=role_id,
            name=data.name,
            description=data.description,
            permission_ids=data.permission_ids,
        )
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(e))

    if not role:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Rol no encontrado")

    return RoleRead.model_validate(role)
