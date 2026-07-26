from app.core.config import settings
from app.services.email.base import EmailProvider
from app.services.email.console_provider import ConsoleProvider
from app.services.email.resend_provider import ResendProvider


def get_email_provider() -> EmailProvider:
    if settings.RESEND_API_KEY:
        return ResendProvider()
    return ConsoleProvider()
