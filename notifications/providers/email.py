import logging
import smtplib
import ssl

from email.message import EmailMessage

from config import notifications as settings
from notifications.providers.base import NotificationProvider


logger = logging.getLogger(__name__)


class EmailProvider(NotificationProvider):
    """
    Deliver incident notifications through SMTP email.
    """

    def send(self, event: dict) -> bool:

        if not settings.EMAIL_ENABLED:
            logger.info("Email notifications are disabled.")
            return False

        try:
            message = EmailMessage()

            message["Subject"] = (
                f"[{event['severity'].upper()}] "
                f"Incident {event['event'].upper()} - "
                f"{event['container_name']}"
            )

            message["From"] = settings.EMAIL_FROM
            message["To"] = ", ".join(settings.EMAIL_TO)

            message.set_content(
                self.build_message(event)
            )

            with smtplib.SMTP(
                settings.SMTP_HOST,
                settings.SMTP_PORT,
                timeout=settings.SMTP_TIMEOUT
            ) as smtp:

                smtp.ehlo()

                if settings.SMTP_USE_TLS:
                    smtp.starttls(
                        context=ssl.create_default_context()
                    )
                    smtp.ehlo()

                if settings.SMTP_USERNAME:

                    if not settings.SMTP_USE_TLS:
                        raise ValueError(
                            "SMTP authentication requires TLS."
                        )

                    smtp.login(
                        settings.SMTP_USERNAME,
                        settings.SMTP_PASSWORD
                    )

                refused = smtp.send_message(message)

                if refused:
                    logger.warning(
                        "Some email recipients were rejected."
                    )
                    return False

            logger.info(
                "Email notification sent successfully."
            )

            return True

        except Exception:
            logger.exception(
                "Failed to deliver email notification."
            )

            return False

    def build_message(self, event: dict) -> str:
        """
        Generate the email notification body.
        """

        return f"""
Docker Infrastructure Incident Notification

Incident ID: {event['incident_id']}
Event: {event['event'].upper()}
Container: {event['container_name']}
Metric: {event['metric']}
Severity: {event['severity'].upper()}
Value: {event['value']}
Timestamp: {event['updated_at']}

Please investigate this incident using the
Docker Monitoring MCP platform.

This is an automated notification.
"""