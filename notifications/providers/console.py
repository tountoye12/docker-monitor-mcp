import logging
from notifications.providers.base import NotificationProvider

logger = logging.getLogger(__name__)

class ConsoleProvider(NotificationProvider):
    """
    Deliver incident notifications through application logs.
    """

    def send(self, event: dict) -> bool:
        """
        Display an incident notification.
        """

        try:
            message = (
                f"Incident {event['event'].upper()} | "
                f"Container: {event['container_name']} | "
                f"Metric: {event['metric']} | "
                f"Severity: {event['severity']} | "
                f"Value: {event['value']} | "
                f"Timestamp: {event['updated_at']}"
            )

            if event["severity"] == "critical":
                logger.critical(message)

            elif event["severity"] == "warning":
                logger.warning(message)

            else:
                logger.info(message)

            return True

        except Exception:
            logger.exception(
                "Failed to deliver console notification."
            )

            return False