import unittest
import tempfile

from pathlib import Path
from datetime import datetime, timezone
from unittest.mock import patch

from storage import database
from incidents.manager import IncidentManager


class TestDatabaseTransactions(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        database_path = (
            Path(self.temp_dir.name) / "test.db"
        )

        patcher = patch(
            "storage.database.DATABASE_PATH",
            database_path
        )

        patcher.start()
        self.addCleanup(patcher.stop)

        database.initialize_database()

        self.manager = IncidentManager()

        self.manager.process_incident(
            "test123",
            "test-container",
            "cpu",
            "warning",
            85
        )

        now = datetime.now(timezone.utc).isoformat()

        self.report = {
            "started_at": now,
            "completed_at": now,
            "duration_seconds": 1.0,
            "summary": {
                "total_containers": 1,
                "normal": 0,
                "warning": 1,
                "critical": 0,
                "unknown": 0
            },
            "containers": []
        }

    def test_transaction_commit(self):

        report_id = database.save_monitoring_cycle(
            self.report,
            self.manager.active_incidents,
            self.manager.incident_history
        )

        self.assertGreater(report_id, 0)

        self.assertEqual(
            database.get_latest_report(),
            self.report
        )

        self.assertEqual(
            len(database.get_active_incidents()), 1
        )

        self.assertEqual(
            len(database.get_incident_history()), 1
        )

    def test_transaction_rollback(self):

        # Simulate an invalid incident history event
        invalid_event = {
            "incident_id": "test123:cpu"
        }

        with self.assertRaises(KeyError):

            database.save_monitoring_cycle(
                self.report,
                self.manager.active_incidents,
                [invalid_event]
            )

        # Verify that all changes were rolled back
        self.assertIsNone(
            database.get_latest_report()
        )

        self.assertEqual(
            len(database.get_active_incidents()), 0
        )

        self.assertEqual(
            len(database.get_incident_history()), 0
        )


if __name__ == "__main__":
    unittest.main()