import unittest

from monitoring.engine import MonitoringEngine
from monitoring.scheduler import MonitoringScheduler
from incidents.manager import IncidentManager

from config.thresholds import (
    COLLECTION_FAILURE_WARNING,
    COLLECTION_FAILURE_CRITICAL
)


class TestCollectionIncidents(unittest.TestCase):

    def setUp(self):

        self.engine = MonitoringEngine()

        # Initialize scheduler without database access
        self.scheduler = MonitoringScheduler.__new__(
            MonitoringScheduler
        )

        self.scheduler.incident_manager = IncidentManager()

    def simulate_collection(self, success: bool):

        result = self.engine.track_collection_failure(
            "test123",
            "logs",
            success
        )

        report = {
            "containers": [
                {
                    "id": "test123",
                    "name": "test-container",
                    "health": {},
                    "resources": {},
                    "logs": {},
                    "collection": {
                        "logs": result
                    }
                }
            ]
        }

        self.scheduler.process_monitoring_report(report)

    def test_collection_incident_lifecycle(self):

        manager = self.scheduler.incident_manager

        incident_id = "test123:collection_logs"

        # Failures below the warning threshold
        for _ in range(COLLECTION_FAILURE_WARNING - 1):
            self.simulate_collection(False)

        self.assertEqual(len(manager.active_incidents), 0)

        # Reach warning threshold
        self.simulate_collection(False)

        self.assertEqual(
            manager.active_incidents[incident_id]["severity"],
            "warning"
        )

        # Reach critical threshold
        for _ in range(
            COLLECTION_FAILURE_CRITICAL
            - COLLECTION_FAILURE_WARNING
        ):
            self.simulate_collection(False)

        self.assertEqual(
            manager.active_incidents[incident_id]["severity"],
            "critical"
        )

        # Additional failure must not duplicate the incident
        self.simulate_collection(False)

        self.assertEqual(len(manager.active_incidents), 1)
        self.assertEqual(len(manager.incident_history), 2)

        # Successful collection resolves the incident
        self.simulate_collection(True)

        self.assertEqual(len(manager.active_incidents), 0)

        events = [
            event["event"]
            for event in manager.incident_history
        ]

        self.assertEqual(
            events,
            ["opened", "escalated", "resolved"]
        )


if __name__ == "__main__":
    unittest.main()