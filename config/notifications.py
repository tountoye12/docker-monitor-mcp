import os


EMAIL_ENABLED = os.getenv(
    "EMAIL_ENABLED", "false"
).lower() == "true"

SMTP_HOST = os.getenv("SMTP_HOST", "localhost")

SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))

SMTP_USERNAME = os.getenv("SMTP_USERNAME", "")

SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")

SMTP_USE_TLS = os.getenv(
    "SMTP_USE_TLS", "true"
).lower() == "true"

SMTP_TIMEOUT = int(os.getenv("SMTP_TIMEOUT", "10"))

EMAIL_FROM = os.getenv("EMAIL_FROM", "")

EMAIL_TO = [
    address.strip()
    for address in os.getenv("EMAIL_TO", "").split(",")
    if address.strip()
]


def validate_email_config() -> None:
    """
    Validate SMTP configuration when email notifications
    are enabled.
    """

    if not EMAIL_ENABLED:
        return

    if not SMTP_HOST.strip():
        raise ValueError("SMTP_HOST is required.")

    if not 1 <= SMTP_PORT <= 65535:
        raise ValueError("Invalid SMTP_PORT.")

    if SMTP_TIMEOUT <= 0:
        raise ValueError("SMTP_TIMEOUT must be positive.")

    if not EMAIL_FROM:
        raise ValueError("EMAIL_FROM is required.")

    if not EMAIL_TO:
        raise ValueError(
            "At least one email recipient is required."
        )

    if bool(SMTP_USERNAME) != bool(SMTP_PASSWORD):
        raise ValueError(
            "SMTP username and password must be provided together."
        )

    if SMTP_USERNAME and not SMTP_USE_TLS:
        raise ValueError(
            "SMTP authentication requires TLS."
        )

    if SMTP_PORT == 465:
        raise ValueError(
            "Implicit TLS is not supported. Use a STARTTLS port."
        )