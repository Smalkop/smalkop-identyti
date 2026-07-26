import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_internal_api_key
from app.core.security import decode_token
from app.db.engine import get_db
from app.schemas.auth import VerifyTokenRequest, VerifyTokenResponse
from app.services.role_service import get_user_permissions, get_user_role_names
from app.services.user_service import get_user_by_id

router = APIRouter(prefix="/internal", tags=["internal"])


@router.post("/verify-token")
async def verify_token(
    req: VerifyTokenRequest,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(get_internal_api_key),
):
    try:
        payload = decode_token(req.access_token)
        if payload.get("type") != "access":
            return VerifyTokenResponse(valid=False)

        user_id = payload.get("sub")
        if not user_id:
            return VerifyTokenResponse(valid=False)

        user = await get_user_by_id(db, uuid.UUID(user_id))
        if not user or user.status.value != "active":
            return VerifyTokenResponse(valid=False)

        roles = await get_user_role_names(db, user.id)
        permissions = await get_user_permissions(db, user.id)

        return VerifyTokenResponse(
            valid=True,
            user={
                "id": str(user.id),
                "email": user.email,
                "full_name": user.full_name,
                "roles": roles,
                "permissions": [p.name for p in permissions],
            },
        )
    except Exception:
        return VerifyTokenResponse(valid=False)
