import logging
import time

from config.thresholds import MONITORING_INTERVAL
from monitoring.engine import MonitoringEngine
from incidents.manager import IncidentManager

from notifications.manager import NotificationManager
from notifications.providers.console import ConsoleProvider

from config import notifications as notification_settings
from notifications.providers.email import EmailProvider

from storage.database import (
    initialize_database,
    get_active_incidents,
    save_monitoring_cycle,
)

from config.settings import (
    DATABASE_CLEANUP_INTERVAL,
    validate_retention_config
)

from storage.database import cleanup_expired_records


logger = logging.getLogger(__name__)


class MonitoringScheduler:
    """
    Schedule continuous infrastructure monitoring.
    """

    def __init__(self):
        initialize_database()

        self.engine = MonitoringEngine()
        self.incident_manager = IncidentManager()
        self.interval = MONITORING_INTERVAL

        self.notification_manager = NotificationManager()

        self.configure_notifications()

        self.restore_incidents()


        validate_retention_config()

        self.cleanup_interval = DATABASE_CLEANUP_INTERVAL

        self.last_cleanup = time.monotonic()


        logger.info(
            "Monitoring scheduler initialized."
        )
    def start(self) -> None:
        """
        Start continuous infrastructure monitoring.
        """

        logger.info(
            "Starting monitoring every %s seconds.",
            self.interval
        )

        try:
            while True:
                try:
                    report = self.engine.run_monitoring_cycle()

                    # Process infrastructure incidents
                    self.process_monitoring_report(report)

                    # Preserve new incident events
                    events = self.incident_manager.incident_history.copy()

                    # Persist monitoring data to SQLite
                    self.persist_monitoring_data(report)

                    # Deliver notifications
                    self.send_notifications(events)
                    self.run_database_cleanup()

                    logger.info(
                        "Monitoring summary: %s",
                        report["summary"]
                    )

                    logger.info(
                        "Active incidents: %s",
                        len(self.incident_manager.active_incidents)
                    )

                except Exception:
                    logger.exception("Monitoring cycle failed.")

                time.sleep(self.interval)

        except KeyboardInterrupt:
            logger.info("Monitoring scheduler stopped.")


    def process_monitoring_report(self, report: dict) -> None:
        """
        Process container monitoring results for incidents.
        """

        for container in report.get("containers", []):

            container_id = container["id"]
            container_name = container["name"]

            health = container.get("health", {})
            resources = container.get("resources", {})
            logs = container.get("logs", {})

            metrics = [
                ("status", health, "status_severity", "status"),
                ("health", health, "health_severity", "health"),
                ("restarts", health, "restart_severity", "restart_increase"),
                ("cpu", resources, "cpu_severity", "cpu_percent"),
                ("memory", resources, "memory_severity", "memory_percent"),
                ("logs", logs, "error_severity", "new_errors"),
            ]

            for metric, data, severity_key, value_key in metrics:

                self.incident_manager.process_incident(
                    container_id,
                    container_name,
                    metric,
                    data.get(severity_key, "unknown"),
                    data.get(value_key)
                )
                        # Process monitoring collection failures
            collection = container.get("collection", {})

            for collection_type, result in collection.items():

                severity = result["collection_severity"]

                # A failed collection below the alert threshold
                # must not resolve an existing incident.
                if (
                    not result["collection_success"]
                    and severity == "normal"
                ):
                    severity = "unknown"

                self.incident_manager.process_incident(
                    container_id,
                    container_name,
                    f"collection_{collection_type}",
                    severity,
                    result["failure_count"]
                )

    def restore_incidents(self) -> None:
        """
        Restore previously active incidents from SQLite.
        """
        incidents = get_active_incidents()

        self.incident_manager.active_incidents = {
            incident["incident_id"]: incident
            for incident in incidents
        }

        logger.info(
            "Restored %s active incidents.",
            len(incidents)
        )

    def persist_monitoring_data(self, report: dict) -> None:
        """
        Persist monitoring data using an atomic transaction.
        """

        report_id = save_monitoring_cycle(
            report,
            self.incident_manager.active_incidents,
            self.incident_manager.incident_history
        )

        # Clear history only after successful persistence
        self.incident_manager.incident_history.clear()

        logger.info(
            "Monitoring cycle persisted successfully. Report ID: %s",
            report_id
        )

    def send_notifications(self, events: list[dict]) -> None:
        """
        Deliver notifications for new incident lifecycle events.
        """

        for event in events:

            results = self.notification_manager.notify(event)

            logger.info(
                "Notification delivery results: %s",
                results
            )


    def configure_notifications(self) -> None:
        """
        Configure and register notification providers.
        """

        self.notification_manager.register_provider(
            ConsoleProvider()
        )

        if notification_settings.EMAIL_ENABLED:

            try:
                notification_settings.validate_email_config()

                self.notification_manager.register_provider(
                    EmailProvider()
                )

                logger.info("Email notifications enabled.")

            except ValueError as error:
                logger.error(
                    "Email notifications disabled: %s",
                    error
                )

        else:
            logger.info("Email notifications disabled.")

    def run_database_cleanup(self) -> None:
        """
        Execute database cleanup when the configured
        interval has elapsed.
        """

        current_time = time.monotonic()

        elapsed = current_time - self.last_cleanup

        if elapsed < self.cleanup_interval:
            return

        try:
            result = cleanup_expired_records()

            logger.info(
                "Scheduled database cleanup: %s",
                result
            )

        except Exception:
            logger.exception(
                "Scheduled database cleanup failed."
            )

        finally:
            self.last_cleanup = time.monotonic()


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )

    scheduler = MonitoringScheduler()
    scheduler.start()


if __name__ == "__main__":
    main()