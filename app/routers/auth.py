import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user
from app.core.config import settings
from app.core.rate_limit import limiter
from app.db.engine import get_db
from app.models.user import User
from app.schemas.auth import (
    ForgotPasswordRequest,
    LoginRequest,
    RefreshRequest,
    RefreshResponse,
    RegisterRequest,
    ResetPasswordRequest,
    TokenResponse,
    VerifyEmailRequest,
)
from app.schemas.common import MessageResponse
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    req: RegisterRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    ip = request.client.host if request.client else None
    try:
        user = await auth_service.register(db, req, ip_address=ip)
    except ValueError as e:
        raise HTTPException(status.HTTP_409_CONFLICT, str(e))

    return {
        "id": str(user.id),
        "email": user.email,
        "full_name": user.full_name,
        "status": user.status.value,
        "message": "Registro exitoso. Revisá tu email para verificar la cuenta.",
    }


@router.post("/login")
@limiter.limit(lambda: f"{settings.RATE_LIMIT_LOGIN_PER_MINUTE}/minute")
async def login(
    req: LoginRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    ip = request.client.host if request.client else None
    try:
        access_token, refresh_token, expires_in = await auth_service.login(
            db, req.email, req.password, ip_address=ip
        )
    except ValueError as e:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, str(e))

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=expires_in,
    )


@router.post("/refresh")
async def refresh(
    req: RefreshRequest,
    db: AsyncSession = Depends(get_db),
):
    try:
        access_token, expires_in = await auth_service.refresh(
            db, req.refresh_token
        )
    except ValueError as e:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, str(e))

    return RefreshResponse(access_token=access_token, expires_in=expires_in)


@router.post("/logout")
async def logout(
    req: RefreshRequest | None = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    refresh_token = req.refresh_token if req else None
    await auth_service.logout(db, current_user.id, refresh_token)
    return MessageResponse(message="Sesión cerrada exitosamente")


@router.post("/verify-email")
async def verify_email(
    req: VerifyEmailRequest,
    db: AsyncSession = Depends(get_db),
):
    try:
        await auth_service.verify_email(db, req.token)
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(e))

    return MessageResponse(message="Email verificado exitosamente")


@router.post("/forgot-password")
@limiter.limit(lambda: f"{settings.RATE_LIMIT_FORGOT_PASSWORD_PER_MINUTE}/minute")
async def forgot_password(
    req: ForgotPasswordRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    await auth_service.forgot_password(db, req.email)
    return MessageResponse(
        message="Si el email existe, recibirás un enlace de recuperación"
    )


@router.post("/reset-password")
async def reset_password(
    req: ResetPasswordRequest,
    db: AsyncSession = Depends(get_db),
):
    try:
        await auth_service.reset_password(db, req.token, req.new_password)
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(e))

    return MessageResponse(message="Contraseña restablecida exitosamente")
