import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user, require_permission
from app.core.security import decode_token
from app.db.engine import get_db
from app.models.user import User
from app.schemas.role import SessionRead
from app.services import session_service
from app.services.role_service import get_user_permission_names

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.get("")
async def list_sessions(
    user_id: str | None = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not user_id or user_id == "me":
        perms = await get_user_permission_names(db, current_user.id)
        if "self.sessions" not in perms:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "No tiene permiso para esta acción")
        sessions = await session_service.get_user_sessions(db, current_user.id)
    elif user_id == "all":
        perms = await get_user_permission_names(db, current_user.id)
        if "users.manage" not in perms:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "No tiene permiso para esta acción")
        sessions = await session_service.get_all_sessions(db)
    else:
        perms = await get_user_permission_names(db, current_user.id)
        if "users.manage" not in perms:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "No tiene permiso para esta acción")
        try:
            parsed = uuid.UUID(user_id)
        except ValueError:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "ID de usuario inválido")
        sessions = await session_service.get_user_sessions(db, parsed)
    return [SessionRead.model_validate(s) for s in sessions]


@router.delete("/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def revoke_session(
    session_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    session = await session_service.get_session(db, session_id)
    if not session:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Sesión no encontrada")

    if session.user_id != current_user.id:
        perms = await get_user_permission_names(db, current_user.id)
        if "users.manage" not in perms:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "No tiene permiso para esta acción")
    else:
        perms = await get_user_permission_names(db, current_user.id)
        if "self.sessions" not in perms:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "No tiene permiso para esta acción")

    success = await session_service.revoke_session(db, session_id)
    if not success:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, "Sesión no encontrada"
        )
