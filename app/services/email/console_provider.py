import structlog

from app.services.email.base import EmailProvider

logger = structlog.get_logger()


class ConsoleProvider(EmailProvider):
    async def send(self, to: str, subject: str, html_body: str) -> None:
        logger.info(
            "email_not_sent_console_provider",
            to=to,
            subject=subject,
            html_length=len(html_body),
        )
