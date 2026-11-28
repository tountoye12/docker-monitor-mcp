import unittest
import tempfile

from pathlib import Path
from datetime import datetime, timezone, timedelta
from unittest.mock import patch

from storage import database
from incidents.manager import IncidentManager


class TestDatabaseRetention(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        patcher = patch(
            "storage.database.DATABASE_PATH",
            Path(self.temp_dir.name) / "test.db"
        )

        patcher.start()
        self.addCleanup(patcher.stop)

        database.initialize_database()

    def create_report(self, days_old):

        timestamp = (
            datetime.now(timezone.utc)
            - timedelta(days=days_old)
        ).isoformat()

        return {
            "started_at": timestamp,
            "completed_at": timestamp,
            "duration_seconds": 1.0,
            "summary": {},
            "containers": []
        }

    def test_expired_reports_deleted(self):

        retention = database.MONITORING_REPORT_RETENTION_DAYS

        database.save_monitoring_report(
            self.create_report(retention + 1)
        )

        result = database.cleanup_expired_records()

        self.assertEqual(result["deleted_reports"], 1)
        self.assertIsNone(database.get_latest_report())

    def test_recent_reports_preserved(self):

        report = self.create_report(0)

        database.save_monitoring_report(report)

        result = database.cleanup_expired_records()

        self.assertEqual(result["deleted_reports"], 0)

        self.assertEqual(
            database.get_latest_report(),
            report
        )

    def test_expired_incident_history_deleted(self):

        manager = IncidentManager()

        manager.process_incident(
            "test123", "test-container",
            "cpu", "warning", 85
        )

        manager.process_incident(
            "test123", "test-container",
            "cpu", "normal", 20
        )

        timestamp = (
            datetime.now(timezone.utc)
            - timedelta(
                days=database.INCIDENT_HISTORY_RETENTION_DAYS + 1
            )
        ).isoformat()

        for event in manager.incident_history:
            event["updated_at"] = timestamp

        database.save_incident_history(
            manager.incident_history
        )

        result = database.cleanup_expired_records()

        self.assertEqual(
            result["deleted_incident_events"], 2
        )

        self.assertEqual(
            len(database.get_incident_history()), 0
        )

    def test_active_incident_history_preserved(self):

        manager = IncidentManager()

        manager.process_incident(
            "test123", "test-container",
            "cpu", "critical", 98
        )

        timestamp = (
            datetime.now(timezone.utc)
            - timedelta(
                days=database.INCIDENT_HISTORY_RETENTION_DAYS + 1
            )
        ).isoformat()

        for event in manager.incident_history:
            event["updated_at"] = timestamp

        database.save_active_incidents(
            manager.active_incidents
        )

        database.save_incident_history(
            manager.incident_history
        )

        result = database.cleanup_expired_records()

        self.assertEqual(
            result["deleted_incident_events"], 0
        )

        self.assertEqual(
            len(database.get_active_incidents()), 1
        )

        self.assertEqual(
            len(database.get_incident_history()), 1
        )


if __name__ == "__main__":
    unittest.main()