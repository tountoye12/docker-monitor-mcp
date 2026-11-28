import json

from storage import database
from config import thresholds


def register_resources(mcp):
    """
    Register infrastructure monitoring MCP resources.
    """

    @mcp.resource("monitoring://summary"
                  , mime_type="application/json"
                  )
    def monitoring_summary() -> str:
        """
        Latest infrastructure monitoring summary.
        """

        report = database.get_latest_report()

        if report is None:
            return json.dumps({
                "error": "No monitoring report available."
            })

        summary = {
            "completed_at": report["completed_at"],
            "duration_seconds": report["duration_seconds"],
            "summary": report["summary"]
        }

        return json.dumps(summary, indent=2)


    @mcp.resource(
        "monitoring://report",
        mime_type="application/json"
    )
    def infrastructure_report() -> str:
        """
        Latest complete infrastructure monitoring report.

        Includes container health, resource utilization,
        restart activity, log evaluations and severity.
        """

        report = database.get_latest_report()

        if report is None:
            return json.dumps({
                "error": "No monitoring report available."
            })

        return json.dumps(report, indent=2)

    @mcp.resource(
        "monitoring://incidents/active",
        mime_type="application/json"
    )
    def active_incidents() -> str:
        """
        Currently active infrastructure incidents,
        including warning and critical conditions.
        """

        incidents = database.get_active_incidents()

        return json.dumps({
            "total_active_incidents": len(incidents),
            "incidents": incidents
        }, indent=2)


    @mcp.resource(
        "monitoring://thresholds",
        mime_type="application/json"
    )
    def monitoring_thresholds() -> str:
        """
        Configured infrastructure monitoring policies
        and severity thresholds.
        """

        policies = {
            "cpu": {
                "warning": thresholds.CPU_WARNING,
                "critical": thresholds.CPU_CRITICAL,
                "unit": "percent"
            },
            "memory": {
                "warning": thresholds.MEMORY_WARNING,
                "critical": thresholds.MEMORY_CRITICAL,
                "unit": "percent"
            },
            "restarts": {
                "warning": thresholds.RESTART_WARNING,
                "critical": thresholds.RESTART_CRITICAL,
                "unit": "count"
            },
            "errors": {
                "warning": thresholds.ERROR_WARNING,
                "critical": thresholds.ERROR_CRITICAL,
                "unit": "count"
            },
            "monitoring": {
                "interval_seconds": thresholds.MONITORING_INTERVAL,
                "stale_after_seconds": thresholds.MONITORING_STALE_AFTER
            },
            "collection_failures": {
                "warning": thresholds.COLLECTION_FAILURE_WARNING,
                "critical": thresholds.COLLECTION_FAILURE_CRITICAL,
                "unit": "consecutive_failures"
            },
        }

        return json.dumps(policies, indent=2)

    
    @mcp.resource(
        "monitoring://containers/{container_name}",
        mime_type="application/json"
    )
    def container_diagnostics(container_name: str) -> str:
        """
        Retrieve the latest stored diagnostics and active
        incidents for a specific Docker container.
        """

        report = database.get_latest_report()

        if report is None:
            return json.dumps({
                "error": "No monitoring report available."
            })

        for container in report["containers"]:

            if container["name"] == container_name:

                incidents = database.get_active_incidents()

                container_incidents = [
                    incident
                    for incident in incidents
                    if incident["container_id"] == container["id"]
                ]

                return json.dumps({
                    "container_name": container_name,
                    "completed_at": report["completed_at"],
                    "diagnostics": container,
                    "total_active_incidents": len(container_incidents),
                    "active_incidents": container_incidents
                }, indent=2)

        return json.dumps({
            "error": f"Container '{container_name}' not found."
        })