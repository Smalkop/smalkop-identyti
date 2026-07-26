import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user, require_permission
from app.db.engine import get_db
from app.models.audit_log import AuditLog
from app.models.user import User

router = APIRouter(prefix="/audit", tags=["audit"])


class AuditLogRead(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID | None
    event_type: str
    timestamp: datetime
    ip_address: str | None
    metadata_json: dict | None

    model_config = {"from_attributes": True}


@router.get("/logs")
async def list_audit_logs(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    event_type: str | None = Query(None),
    user_id: uuid.UUID | None = Query(None),
    from_date: datetime | None = Query(None),
    to_date: datetime | None = Query(None),
    current_user: User = Depends(require_permission("audit.read")),
    db: AsyncSession = Depends(get_db),
):
    query = select(AuditLog).order_by(AuditLog.timestamp.desc())

    if event_type:
        query = query.where(AuditLog.event_type == event_type)
    if user_id:
        query = query.where(AuditLog.user_id == user_id)
    if from_date:
        query = query.where(AuditLog.timestamp >= from_date)
    if to_date:
        query = query.where(AuditLog.timestamp <= to_date)

    count_query = query
    result = await db.execute(count_query)
    total = len(result.scalars().all())

    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    logs = list(result.scalars().all())

    return {
        "items": [AuditLogRead.model_validate(l) for l in logs],
        "total": total,
        "skip": skip,
        "limit": limit,
    }
