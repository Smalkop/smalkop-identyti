import uuid

from fastapi import Depends, Header, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decode_token
from app.db.engine import get_db
from app.models.user import User
from app.services.role_service import get_user_permission_names
from app.services.user_service import get_user_by_id

security_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security_scheme),
    db: AsyncSession = Depends(get_db),
    internal_user_id: str | None = None,
) -> User:
    if internal_user_id:
        user = await get_user_by_id(db, uuid.UUID(internal_user_id))
        if user:
            return user
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Usuario interno no encontrado")

    if not credentials:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Token de acceso requerido",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        payload = decode_token(credentials.credentials)
        if payload.get("type") != "access":
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Tipo de token inválido")
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token inválido")
    except Exception:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Token inválido o expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = await get_user_by_id(db, uuid.UUID(user_id))
    if not user:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Usuario no encontrado")

    return user


async def get_current_admin_user(
    current_user: User = Depends(get_current_user),
) -> User:
    role_names = [r.name for r in current_user.roles]
    if "admin" not in role_names:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Se requiere rol de administrador",
        )
    return current_user


def require_permission(permission_name: str):
    async def _checker(
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
    ) -> User:
        perms = await get_user_permission_names(db, current_user.id)
        if permission_name not in perms:
            raise HTTPException(
                status.HTTP_403_FORBIDDEN,
                "No tiene permiso para realizar esta acción",
            )
        return current_user
    return _checker


async def get_internal_api_key(
    x_smalkop_internal_api_key: str = Header(alias="X-Smalkop-Internal-Api-Key"),
) -> str:
    from app.core.config import settings

    if x_smalkop_internal_api_key != settings.INTERNAL_API_KEY:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Internal API Key inválida",
        )
    return x_smalkop_internal_api_key
