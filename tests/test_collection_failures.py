import unittest

from monitoring.engine import MonitoringEngine
from config.thresholds import (
    COLLECTION_FAILURE_WARNING,
    COLLECTION_FAILURE_CRITICAL
)


class TestCollectionFailures(unittest.TestCase):

    def setUp(self):
        self.engine = MonitoringEngine()

    def test_failure_counter(self):

        result = self.engine.track_collection_failure(
            "test123", "logs", False
        )

        self.assertEqual(result["failure_count"], 1)
        self.assertFalse(result["collection_success"])

    def test_warning_threshold(self):

        for _ in range(COLLECTION_FAILURE_WARNING):

            result = self.engine.track_collection_failure(
                "test123", "logs", False
            )

        self.assertEqual(
            result["collection_severity"], "warning"
        )

    def test_critical_threshold(self):

        for _ in range(COLLECTION_FAILURE_CRITICAL):

            result = self.engine.track_collection_failure(
                "test123", "logs", False
            )

        self.assertEqual(
            result["collection_severity"], "critical"
        )

    def test_successful_collection_resets_counter(self):

        self.engine.track_collection_failure(
            "test123", "logs", False
        )

        result = self.engine.track_collection_failure(
            "test123", "logs", True
        )

        self.assertEqual(result["failure_count"], 0)
        self.assertTrue(result["collection_success"])

        self.assertEqual(
            result["collection_severity"], "normal"
        )

    def test_independent_collection_counters(self):

        self.engine.track_collection_failure(
            "test123", "logs", False
        )

        result = self.engine.track_collection_failure(
            "test123", "stats", True
        )

        self.assertEqual(result["failure_count"], 0)

        self.assertEqual(
            self.engine.collection_failures["test123:logs"],
            1
        )

    def test_independent_container_counters(self):

        self.engine.track_collection_failure(
            "test123", "logs", False
        )

        result = self.engine.track_collection_failure(
            "test456", "logs", False
        )

        self.assertEqual(result["failure_count"], 1)

        self.assertEqual(
            self.engine.collection_failures["test123:logs"],
            1
        )


if __name__ == "__main__":
    unittest.main()