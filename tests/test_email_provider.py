import unittest

from unittest.mock import patch

from notifications.providers.email import EmailProvider

import smtplib


class TestEmailProvider(unittest.TestCase):

    @patch("notifications.providers.email.smtplib.SMTP")
    @patch("notifications.providers.email.settings")
    def test_send_email(self, settings, mock_smtp):

        # Simulated SMTP configuration
        settings.EMAIL_ENABLED = True
        settings.SMTP_HOST = "smtp.example.com"
        settings.SMTP_PORT = 587
        settings.SMTP_TIMEOUT = 10
        settings.SMTP_USE_TLS = True
        settings.SMTP_USERNAME = "test-user"
        settings.SMTP_PASSWORD = "fake-password"
        settings.EMAIL_FROM = "monitor@example.com"
        settings.EMAIL_TO = ["admin@example.com"]

        # Simulated SMTP connection
        smtp = mock_smtp.return_value.__enter__.return_value

        smtp.send_message.return_value = {}

        # Simulated incident event
        event = {
            "incident_id": "test123:cpu",
            "event": "opened",
            "container_name": "test-container",
            "metric": "cpu",
            "severity": "warning",
            "value": 85,
            "updated_at": "2026-11-28T12:00:00+00:00"
        }

        provider = EmailProvider()

        result = provider.send(event)

        # Validate notification delivery
        self.assertTrue(result)

        smtp.starttls.assert_called_once()

        smtp.login.assert_called_once_with(
            "test-user",
            "fake-password"
        )

        smtp.send_message.assert_called_once()

        # Validate email content
        message = smtp.send_message.call_args.args[0]

        self.assertEqual(
            message["Subject"],
            "[WARNING] Incident OPENED - test-container"
        )

        self.assertIn(
            "test123:cpu",
            message.get_content()
        )

    @patch("notifications.providers.email.smtplib.SMTP")
    @patch("notifications.providers.email.settings")
    def test_email_delivery_failure(self, settings, mock_smtp):

        settings.EMAIL_ENABLED = True
        settings.SMTP_HOST = "smtp.example.com"
        settings.SMTP_PORT = 587
        settings.SMTP_TIMEOUT = 10
        settings.SMTP_USE_TLS = True
        settings.SMTP_USERNAME = "test-user"
        settings.SMTP_PASSWORD = "fake-password"
        settings.EMAIL_FROM = "monitor@example.com"
        settings.EMAIL_TO = ["admin@example.com"]

        # Simulate SMTP connection failure
        mock_smtp.side_effect = smtplib.SMTPConnectError(
            421,
            "Service unavailable"
        )

        event = {
            "incident_id": "test123:cpu",
            "event": "opened",
            "container_name": "test-container",
            "metric": "cpu",
            "severity": "critical",
            "value": 98,
            "updated_at": "2026-11-28T12:00:00+00:00"
        }

        provider = EmailProvider()

        with self.assertLogs(
            "notifications.providers.email",
            level="ERROR"
        ):
            result = provider.send(event)

        self.assertFalse(result)

        mock_smtp.assert_called_once()


if __name__ == "__main__":
    unittest.main()