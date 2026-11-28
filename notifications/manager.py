import logging

from notifications.providers.base import NotificationProvider


logger = logging.getLogger(__name__)


class NotificationManager:
    """
    Coordinate incident notifications across multiple providers.
    """

    def __init__(self):
        self.providers: list[NotificationProvider] = []

    def register_provider(
        self,
        provider: NotificationProvider
    ) -> None:
        """
        Register a notification provider.
        """

        self.providers.append(provider)

        logger.info(
            "Registered notification provider: %s",
            provider.__class__.__name__
        )

    def notify(self, event: dict) -> dict:
        """
        Send an incident event to all registered providers.
        """

        results = {}

        for provider in self.providers:

            provider_name = provider.__class__.__name__

            try:
                results[provider_name] = provider.send(event)

            except Exception:
                logger.exception(
                    "Notification provider failed: %s",
                    provider_name
                )

                results[provider_name] = False

        return results