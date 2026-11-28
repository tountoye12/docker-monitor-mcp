import unittest

from unittest.mock import patch

from monitoring.scheduler import MonitoringScheduler


class TestDatabaseCleanupScheduler(unittest.TestCase):

    def setUp(self):

        self.scheduler = MonitoringScheduler.__new__(
            MonitoringScheduler
        )

        self.scheduler.cleanup_interval = 86400
        self.scheduler.last_cleanup = 1000.0

    @patch("monitoring.scheduler.cleanup_expired_records")
    @patch("monitoring.scheduler.time.monotonic")
    def test_cleanup_not_due(self, mock_time, mock_cleanup):

        mock_time.return_value = 2000.0

        self.scheduler.run_database_cleanup()

        mock_cleanup.assert_not_called()

        self.assertEqual(
            self.scheduler.last_cleanup, 1000.0
        )

    @patch("monitoring.scheduler.cleanup_expired_records")
    @patch("monitoring.scheduler.time.monotonic")
    def test_cleanup_due(self, mock_time, mock_cleanup):

        mock_time.return_value = 87400.0

        mock_cleanup.return_value = {
            "deleted_reports": 10,
            "deleted_incident_events": 5
        }

        self.scheduler.run_database_cleanup()

        mock_cleanup.assert_called_once()

        self.assertEqual(
            self.scheduler.last_cleanup, 87400.0
        )

    @patch("monitoring.scheduler.cleanup_expired_records")
    @patch("monitoring.scheduler.time.monotonic")
    def test_cleanup_failure(self, mock_time, mock_cleanup):

        mock_time.return_value = 87400.0

        mock_cleanup.side_effect = RuntimeError(
            "Simulated database cleanup failure"
        )

        with self.assertLogs(
            "monitoring.scheduler",
            level="ERROR"
        ):
            self.scheduler.run_database_cleanup()

        mock_cleanup.assert_called_once()

        self.assertEqual(
            self.scheduler.last_cleanup, 87400.0
        )


if __name__ == "__main__":
    unittest.main()