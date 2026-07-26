import hashlib
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import (
    create_access_token,
    create_refresh_token,
    create_verification_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.role import Role
from app.models.session import Session
from app.models.user import User, Language, UserStatus
from app.schemas.auth import RegisterRequest
from app.services.audit_service import log_event
from app.services.email import get_email_provider

EMAIL_TEMPLATES = {
    "verify_email": {
        "subject": "Confirma tu email - Smalkop Identity",
        "html": "<h2>Bienvenido a Smalkop</h2><p>Hacé clic en el siguiente enlace para confirmar tu email:</p><p><a href='{link}'>Confirmar email</a></p><p>Este enlace expira en 24 horas.</p>",
    },
    "password_reset": {
        "subject": "Recuperación de contraseña - Smalkop Identity",
        "html": "<h2>Restablecer contraseña</h2><p>Hacé clic en el siguiente enlace para crear una nueva contraseña:</p><p><a href='{link}'>Restablecer contraseña</a></p><p>Este enlace expira en 30 minutos.</p><p>Si no solicitaste este cambio, ignorá este mensaje.</p>",
    },
}


async def register(
    session: AsyncSession, req: RegisterRequest, ip_address: str | None = None
) -> User:
    existing = await session.execute(
        select(User).where(
            (User.email == req.email) | (User.cedula == req.cedula)
        )
    )
    if existing.first():
        raise ValueError("El email o la cédula ya están registrados")

    user = User(
        full_name=req.full_name,
        email=req.email,
        cedula=req.cedula,
        ruc=req.ruc,
        phone=req.phone,
        password_hash=hash_password(req.password),
        preferred_language=Language(req.preferred_language),
    )
    session.add(user)
    await session.flush()

    result = await session.execute(
        select(Role).where(Role.name == "operator")
    )
    operator_role = result.scalar_one_or_none()
    if operator_role:
        user.roles.append(operator_role)

    verify_token = create_verification_token(
        str(user.id),
        "email_verify",
        settings.VERIFICATION_TOKEN_EXPIRE_HOURS * 60,
    )

    email_provider = get_email_provider()
    await email_provider.send(
        to=user.email,
        subject=EMAIL_TEMPLATES["verify_email"]["subject"],
        html_body=EMAIL_TEMPLATES["verify_email"]["html"].format(
            link=f"https://{settings.APP_NAME}/verify-email?token={verify_token}"
        ),
    )

    await log_event(
        session, "register", user_id=user.id, ip_address=ip_address
    )

    return user


async def login(
    session: AsyncSession, email: str, password: str, ip_address: str | None = None
) -> tuple[str, str, int]:
    result = await session.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    if not user or not verify_password(password, user.password_hash):
        await log_event(session, "login_failed", ip_address=ip_address)
        raise ValueError("Credenciales inválidas")

    if user.status != UserStatus.active:
        await log_event(
            session,
            "login_failed",
            user_id=user.id,
            ip_address=ip_address,
            metadata={"reason": f"user_status_{user.status.value}"},
        )
        raise ValueError("La cuenta no está activa")

    access_token = create_access_token(str(user.id))
    refresh_token, jti = create_refresh_token(str(user.id))

    refresh_hash = hashlib.sha256(refresh_token.encode()).hexdigest()
    session_obj = Session(
        user_id=user.id,
        refresh_token_hash=refresh_hash,
        expires_at=datetime.now(timezone.utc)
        + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
    )
    session.add(session_obj)

    await log_event(
        session, "login_success", user_id=user.id, ip_address=ip_address
    )

    return access_token, refresh_token, settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60


async def refresh(
    session: AsyncSession, refresh_token: str
) -> tuple[str, int]:
    try:
        payload = decode_token(refresh_token)
    except Exception:
        raise ValueError("Token inválido o expirado")

    if payload.get("type") != "refresh":
        raise ValueError("Tipo de token incorrecto")

    token_hash = hashlib.sha256(refresh_token.encode()).hexdigest()
    result = await session.execute(
        select(Session).where(Session.refresh_token_hash == token_hash)
    )
    session_obj = result.scalar_one_or_none()

    if not session_obj or session_obj.revoked:
        raise ValueError("Sesión inválida o revocada")

    if datetime.now(timezone.utc) > session_obj.expires_at:
        raise ValueError("Sesión expirada")

    session_obj.revoked = True

    new_access = create_access_token(payload["sub"])
    new_refresh, new_jti = create_refresh_token(payload["sub"])
    new_hash = hashlib.sha256(new_refresh.encode()).hexdigest()

    new_session = Session(
        user_id=uuid.UUID(payload["sub"]),
        refresh_token_hash=new_hash,
        expires_at=datetime.now(timezone.utc)
        + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
    )
    session.add(new_session)

    return new_access, settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60


async def logout(
    session: AsyncSession, user_id: uuid.UUID, refresh_token: str | None = None
) -> None:
    if refresh_token:
        token_hash = hashlib.sha256(refresh_token.encode()).hexdigest()
        result = await session.execute(
            select(Session).where(
                Session.refresh_token_hash == token_hash,
                Session.user_id == user_id,
            )
        )
        session_obj = result.scalar_one_or_none()
        if session_obj:
            session_obj.revoked = True
    else:
        result = await session.execute(
            select(Session).where(
                Session.user_id == user_id, Session.revoked == False
            )
        )
        for s in result.scalars().all():
            s.revoked = True

    await log_event(session, "session_revoked", user_id=user_id)


async def verify_email(session: AsyncSession, token: str) -> User:
    try:
        payload = decode_token(token)
    except Exception:
        raise ValueError("Token de verificación inválido o expirado")

    if payload.get("type") != "email_verify":
        raise ValueError("Tipo de token incorrecto")

    result = await session.execute(
        select(User).where(User.id == uuid.UUID(payload["sub"]))
    )
    user = result.scalar_one_or_none()
    if not user:
        raise ValueError("Usuario no encontrado")

    user.email_verified = True
    if user.status == UserStatus.pending_verification:
        user.status = UserStatus.active

    await log_event(session, "email_verified", user_id=user.id)
    return user


async def forgot_password(session: AsyncSession, email: str) -> None:
    result = await session.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    if not user:
        return

    reset_token = create_verification_token(
        str(user.id),
        "password_reset",
        settings.RESET_TOKEN_EXPIRE_MINUTES,
    )

    email_provider = get_email_provider()
    await email_provider.send(
        to=user.email,
        subject=EMAIL_TEMPLATES["password_reset"]["subject"],
        html_body=EMAIL_TEMPLATES["password_reset"]["html"].format(
            link=f"https://{settings.APP_NAME}/reset-password?token={reset_token}"
        ),
    )

    await log_event(session, "password_reset_requested", user_id=user.id)


async def reset_password(session: AsyncSession, token: str, new_password: str) -> None:
    try:
        payload = decode_token(token)
    except Exception:
        raise ValueError("Token de recuperación inválido o expirado")

    if payload.get("type") != "password_reset":
        raise ValueError("Tipo de token incorrecto")

    result = await session.execute(
        select(User).where(User.id == uuid.UUID(payload["sub"]))
    )
    user = result.scalar_one_or_none()
    if not user:
        raise ValueError("Usuario no encontrado")

    user.password_hash = hash_password(new_password)

    result = await session.execute(
        select(Session).where(
            Session.user_id == user.id, Session.revoked == False
        )
    )
    for s in result.scalars().all():
        s.revoked = True

    await log_event(session, "password_reset", user_id=user.id)
