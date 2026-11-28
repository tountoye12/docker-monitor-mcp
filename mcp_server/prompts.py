def register_prompts(mcp):
    """
    Register infrastructure monitoring MCP prompts.
    """

    @mcp.prompt()
    def infrastructure_health_check() -> str:
        """
        Perform a comprehensive infrastructure health assessment.
        """

        return """
        Perform an infrastructure health assessment.

        Follow these steps:

        1. Check monitoring data freshness.
        2. Retrieve the latest monitoring summary.
        3. Identify active warning and critical incidents.
        4. Investigate abnormal containers if necessary.
        5. Provide an overall infrastructure assessment.
        6. Recommend appropriate corrective actions.

        If monitoring data is stale, clearly state this limitation.

        Use only the Docker monitoring MCP tools.
        Do not modify the infrastructure.
        Do not invent missing information.
        """

    @mcp.prompt()
    def container_troubleshooting(container_name: str) -> str:
        """
        Perform a structured diagnostic assessment
        of a specific Docker container.
        """

        return f"""
        Perform a diagnostic assessment of the Docker container:
        {container_name}

        Follow these steps:

        1. Verify monitoring data freshness.
        2. Retrieve the latest stored container diagnostics.
        3. Check the current container status and health.
        4. Retrieve live CPU and memory utilization.
        5. Retrieve configured monitoring thresholds.
        6. Compare stored diagnostics with live metrics.
        7. Investigate recent log errors if necessary.
        8. Identify active incidents affecting the container.
        9. Provide findings and recommended corrective actions.

        Clearly distinguish stored data from live data.

        Use only the Docker monitoring MCP tools.
        Do not modify the infrastructure.
        Do not invent missing information.
        """

    @mcp.prompt()
    def incident_analysis(limit: int = 20) -> str:
        """
        Analyze active and historical infrastructure incidents.
        """

        if not 1 <= limit <= 1000:
            raise ValueError(
                "Limit must be between 1 and 1000."
            )

        return f"""
        Perform an infrastructure incident analysis.

        Follow these steps:

        1. Verify monitoring data freshness.
        2. Retrieve all currently active incidents.
        3. Retrieve the latest {limit} historical incident events.
        4. Identify warning and critical incidents.
        5. Identify recurring problems and escalation patterns.
        6. Review previously resolved incidents.
        7. Investigate affected containers if necessary.
        8. Recommend corrective and preventive actions.

        Prioritize critical incidents over warnings.

        If historical evidence is insufficient, clearly state this.
        Do not assume that zero active incidents means the
        infrastructure is healthy when monitoring data is stale.

        Use only the Docker monitoring MCP tools.
        Do not modify the infrastructure.
        Do not invent missing information.
        """

    @mcp.prompt()
    def daily_monitoring_report() -> str:
        """
        Generate a standardized infrastructure
        monitoring report for administrators.
        """

        return """
        Generate a daily infrastructure monitoring report.

        Collect the following information:

        1. Monitoring data freshness.
        2. Latest infrastructure monitoring summary.
        3. Container health and operational status.
        4. CPU and memory utilization.
        5. Active warning and critical incidents.
        6. Recent historical incident events.
        7. Containers requiring attention.

        Organize the report into these sections:

        - Executive Summary
        - Infrastructure Overview
        - Resource Utilization
        - Active Incidents
        - Recent Incident History
        - Risks and Concerns
        - Recommended Actions
        - Overall Infrastructure Status

        Include the monitoring report timestamp.

        Clearly distinguish normal, warning, critical
        and unknown conditions.

        If monitoring data is stale or unavailable,
        clearly communicate this limitation.

        Use only the Docker monitoring MCP tools.
        Do not modify the infrastructure.
        Do not invent missing information.
        """