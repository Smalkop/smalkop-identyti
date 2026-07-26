import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user, require_permission
from app.db.engine import get_db
from app.models.user import User
from app.schemas.common import MessageResponse
from app.schemas.user import ChangePasswordRequest, UserUpdate
from app.services import user_service
from app.services.role_service import get_user_permission_names

router = APIRouter(prefix="/users", tags=["users"])


def _user_to_dict(u: User) -> dict:
    return {
        "id": str(u.id),
        "full_name": u.full_name,
        "email": u.email,
        "cedula": u.cedula,
        "ruc": u.ruc,
        "phone": u.phone,
        "phone_verified": u.phone_verified,
        "email_verified": u.email_verified,
        "preferred_language": u.preferred_language.value if hasattr(u.preferred_language, "value") else u.preferred_language,
        "status": u.status.value if hasattr(u.status, "value") else u.status,
        "created_at": u.created_at.isoformat() if u.created_at else None,
        "updated_at": u.updated_at.isoformat() if u.updated_at else None,
        "roles": [{"id": str(r.id), "name": r.name} for r in (u.roles or [])],
    }


@router.get("/me")
async def get_me(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return _user_to_dict(current_user)


@router.get("/me/permissions")
async def get_my_permissions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    perms = await get_user_permission_names(db, current_user.id)
    return {"permissions": perms}


@router.patch("/me")
async def update_me(
    data: UserUpdate,
    current_user: User = Depends(require_permission("self.profile")),
    db: AsyncSession = Depends(get_db),
):
    update_dict = data.model_dump(exclude_none=True)
    user = await user_service.update_user(db, current_user.id, update_dict)
    return _user_to_dict(user)


@router.put("/me/password")
async def change_my_password(
    data: ChangePasswordRequest,
    current_user: User = Depends(require_permission("self.password")),
    db: AsyncSession = Depends(get_db),
):
    try:
        await user_service.change_password(
            db, current_user.id, data.current_password, data.new_password
        )
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(e))
    return MessageResponse(message="Contraseña actualizada exitosamente")


@router.get("")
async def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    status: str | None = Query(None),
    search: str | None = Query(None),
    current_user: User = Depends(require_permission("users.manage")),
    db: AsyncSession = Depends(get_db),
):
    users, total = await user_service.get_users(
        db, skip=skip, limit=limit, status=status, search=search
    )
    items = [_user_to_dict(u) for u in users]
    return {"items": items, "total": total, "skip": skip, "limit": limit}


@router.patch("/{user_id}")
async def update_user(
    user_id: uuid.UUID,
    data: UserUpdate,
    current_user: User = Depends(require_permission("users.manage")),
    db: AsyncSession = Depends(get_db),
):
    update_dict = data.model_dump(exclude_none=True)
    user = await user_service.update_user(db, user_id, update_dict)
    if not user:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Usuario no encontrado")

    return _user_to_dict(user)
