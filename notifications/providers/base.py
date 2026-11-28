from abc import ABC, abstractmethod


class NotificationProvider(ABC):
    """
    Base interface for all notification providers.
    """

    @abstractmethod
    def send(self, event: dict) -> bool:
        """
        Send an incident notification.

        Returns:
            True if successful, otherwise False.
        """
        pass