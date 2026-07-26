from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    APP_NAME: str = "Smalkop Identity"
    DEBUG: bool = False

    DATABASE_URL: str = "postgresql+asyncpg://smalkop:smalkop@db:5432/smalkop_identity"

    JWT_SECRET_KEY: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    VERIFICATION_TOKEN_EXPIRE_HOURS: int = 24
    RESET_TOKEN_EXPIRE_MINUTES: int = 30

    INTERNAL_API_KEY: str = "change-me-internal-api-key"

    RESEND_API_KEY: str = ""
    EMAIL_FROM: str = "noreply@smalkop.com"
    EMAIL_FROM_NAME: str = "Smalkop Identity"

    CORS_ORIGINS: str = "*"

    RATE_LIMIT_LOGIN_PER_MINUTE: int = 5
    RATE_LIMIT_FORGOT_PASSWORD_PER_MINUTE: int = 2

    ADMIN_EMAIL: str = "admin@smalkop.com"
    ADMIN_PASSWORD: str = "Admin123!"
    ADMIN_FULL_NAME: str = "Administrador"

    @property
    def sync_database_url(self) -> str:
        return self.DATABASE_URL.replace("+asyncpg", "")


settings = Settings()
