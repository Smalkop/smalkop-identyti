import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr


class UserRead(BaseModel):
    id: uuid.UUID
    full_name: str
    email: str
    cedula: str
    ruc: str | None
    phone: str | None
    phone_verified: bool
    email_verified: bool
    preferred_language: str
    status: str
    created_at: datetime
    updated_at: datetime
    roles: list["RoleRef"] = []

    model_config = {"from_attributes": True}


class RoleRef(BaseModel):
    id: uuid.UUID
    name: str


class UserUpdate(BaseModel):
    full_name: str | None = None
    email: EmailStr | None = None
    cedula: str | None = None
    ruc: str | None = None
    phone: str | None = None
    status: str | None = None
    role_ids: list[uuid.UUID] | None = None


class UserList(BaseModel):
    items: list[UserRead]
    total: int
    skip: int = 0
    limit: int = 50


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str
