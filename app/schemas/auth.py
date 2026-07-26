import re

from pydantic import BaseModel, EmailStr, field_validator


CEDULA_PATTERN = re.compile(r"^\d{1,3}\.\d{3}\.\d{3}-\d$|^\d{4,9}$")
RUC_PATTERN = re.compile(r"^\d{6,8}-\d$|^\d{6,9}$")


class RegisterRequest(BaseModel):
    full_name: str
    email: EmailStr
    cedula: str
    ruc: str | None = None
    phone: str | None = None
    password: str
    preferred_language: str = "es"

    @field_validator("cedula")
    @classmethod
    def validate_cedula(cls, v: str) -> str:
        if not CEDULA_PATTERN.match(v):
            raise ValueError(
                "Cédula inválida. Formato esperado: 1.234.567-8 o solo dígitos"
            )
        return v

    @field_validator("ruc")
    @classmethod
    def validate_ruc(cls, v: str | None) -> str | None:
        if v is not None and not RUC_PATTERN.match(v):
            raise ValueError(
                "RUC inválido. Formato esperado: 1234567-8 o solo dígitos"
            )
        return v

    @field_validator("preferred_language")
    @classmethod
    def validate_language(cls, v: str) -> str:
        if v not in ("es", "gn"):
            raise ValueError("Idioma debe ser 'es' o 'gn'")
        return v

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("La contraseña debe tener al menos 8 caracteres")
        return v

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str | None) -> str | None:
        if v is not None and not v.startswith("+595"):
            raise ValueError("El teléfono debe estar en formato +595XXXXXXXXX")
        return v


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class RefreshRequest(BaseModel):
    refresh_token: str


class RefreshResponse(BaseModel):
    access_token: str
    expires_in: int


class VerifyEmailRequest(BaseModel):
    token: str


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str

    @field_validator("new_password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("La contraseña debe tener al menos 8 caracteres")
        return v


class VerifyTokenRequest(BaseModel):
    access_token: str


class VerifyTokenResponse(BaseModel):
    valid: bool
    user: dict | None = None
