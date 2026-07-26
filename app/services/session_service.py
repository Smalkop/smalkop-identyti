import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.session import Session
from app.services.audit_service import log_event


async def get_all_sessions(session: AsyncSession) -> list[Session]:
    result = await session.execute(
        select(Session).order_by(Session.created_at.desc())
    )
    return list(result.scalars().all())


async def get_user_sessions(
    session: AsyncSession, user_id: uuid.UUID
) -> list[Session]:
    result = await session.execute(
        select(Session)
        .where(Session.user_id == user_id, Session.revoked == False)
        .order_by(Session.created_at.desc())
    )
    return list(result.scalars().all())


async def get_session(
    session: AsyncSession, session_id: uuid.UUID
) -> Session | None:
    result = await session.execute(
        select(Session).where(Session.id == session_id)
    )
    return result.scalar_one_or_none()


async def revoke_session(
    session: AsyncSession, session_id: uuid.UUID, user_id: uuid.UUID | None = None
) -> bool:
    query = select(Session).where(Session.id == session_id)
    if user_id:
        query = query.where(Session.user_id == user_id)
    result = await session.execute(query)
    s = result.scalar_one_or_none()
    if not s:
        return False

    s.revoked = True
    await log_event(session, "session_revoked", user_id=user_id or s.user_id)
    return True
