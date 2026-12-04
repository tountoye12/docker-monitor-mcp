import os
from pathlib import Path

MCP_HOST = os.getenv("MCP_HOST", "127.0.0.1")
MCP_PORT = int(os.getenv("MCP_PORT", "8001"))

MCP_SERVER_URL = os.getenv(
    "MCP_SERVER_URL",
    "http://127.0.0.1:8001/mcp"
)

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_PATH = Path(
    os.getenv(
        "DATABASE_PATH",
        str(BASE_DIR / "data" / "monitoring.db")
    )
)


# Docker API configuration
DOCKER_API_TIMEOUT = int(
    os.getenv("DOCKER_API_TIMEOUT", "60")
)


# Database retention configuration

MONITORING_REPORT_RETENTION_DAYS = int(
    os.getenv("MONITORING_REPORT_RETENTION_DAYS", "30")
)

INCIDENT_HISTORY_RETENTION_DAYS = int(
    os.getenv("INCIDENT_HISTORY_RETENTION_DAYS", "90")
)

DATABASE_CLEANUP_INTERVAL = int(
    os.getenv("DATABASE_CLEANUP_INTERVAL", "86400")
)

def validate_docker_config() -> None:
    """
    Validate Docker API configuration.
    """

    if DOCKER_API_TIMEOUT <= 0:
        raise ValueError(
            "DOCKER_API_TIMEOUT must be positive."
        )

def validate_retention_config() -> None:
    """
    Validate database retention configuration.
    """

    if MONITORING_REPORT_RETENTION_DAYS <= 0:
        raise ValueError(
            "Monitoring report retention must be positive."
        )

    if INCIDENT_HISTORY_RETENTION_DAYS <= 0:
        raise ValueError(
            "Incident history retention must be positive."
        )

    if DATABASE_CLEANUP_INTERVAL <= 0:
        raise ValueError(
            "Database cleanup interval must be positive."
        )