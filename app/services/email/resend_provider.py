import httpx
import structlog

from app.core.config import settings
from app.services.email.base import EmailProvider

logger = structlog.get_logger()


class ResendProvider(EmailProvider):
    BASE_URL = "https://api.resend.com/emails"

    async def send(self, to: str, subject: str, html_body: str) -> None:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.BASE_URL,
                headers={
                    "Authorization": f"Bearer {settings.RESEND_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "from": f"{settings.EMAIL_FROM_NAME} <{settings.EMAIL_FROM}>",
                    "to": [to],
                    "subject": subject,
                    "html": html_body,
                },
            )
            if response.status_code >= 400:
                logger.error(
                    "resend_email_failed",
                    status_code=response.status_code,
                    response_body=response.text,
                    to=to,
                    subject=subject,
                )
                response.raise_for_status()
