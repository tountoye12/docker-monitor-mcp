# Docker Monitoring MCP

An MCP-based infrastructure monitoring platform designed to monitor Docker environments, detect operational issues, manage incidents, and enable AI-assisted infrastructure diagnostics.

**Version:** 1.0.0 — Development Release

**Status:** Operational — Under active development

## 1. Project Overview

Docker Monitoring MCP combines traditional infrastructure monitoring with the Model Context Protocol (MCP), enabling AI assistants to interact with infrastructure monitoring data through a standardized interface.

The platform is designed around modularity, security, extensibility, and Separation of Concerns (SoC).

### Project Objectives

- Enable continuous Docker infrastructure monitoring.
- Detect operational issues before they contribute to downtime.
- Automate incident detection, escalation, and resolution.
- Provide AI-assisted infrastructure troubleshooting.
- Maintain historical monitoring and incident data.
- Restrict infrastructure access to authorized monitoring operations.
- Establish a foundation for fully self-hosted AI infrastructure monitoring.

## 2. System Architecture

```mermaid
flowchart TD
    LLM[Gemini LLM - V1] <--> Goose[Goose AI Assistant]
    Goose <-->|MCP Streamable HTTP| MCP[MCP Server]
    Client[Custom MCP Client] <-->|MCP Streamable HTTP| MCP

    MCP --> Tools[MCP Tools]
    MCP --> Resources[MCP Resources]
    MCP --> Prompts[MCP Prompts]

    Tools --> Service[Docker Service Layer]
    Tools --> DB[(SQLite Database)]
    Resources --> DB

    Scheduler[Monitoring Scheduler] --> Engine[Monitoring Engine]
    Engine --> Service
    Engine --> Incidents[Incident Manager]
    Incidents --> DB
    Incidents --> Notifications[Notification Manager]

    Notifications --> Console[Console Provider]
    Notifications --> Email[SMTP Provider]

    Service --> Proxy[Restricted Docker Socket Proxy]
    Proxy --> Docker[Host Docker Engine]
```

MCP serves as the central interface between infrastructure monitoring capabilities and AI assistants.

The monitoring scheduler operates independently of the AI model, ensuring that infrastructure monitoring continues even when AI services are unavailable.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Containerized application runtime |
| MCP SDK 1.30.0 | Model Context Protocol implementation |
| FastMCP | MCP server framework |
| Docker SDK 7.2.0 | Docker API communication |
| SQLite | Persistent monitoring and incident storage |
| uv | Python dependency management |
| Docker Compose | Application deployment |
| Docker Socket Proxy | Restricted Docker API access |
| Goose | V1 AI assistant |
| Gemini | V1 external LLM inference |
| unittest | Automated testing |
| SMTP | Email notification delivery |

## 4. Project Structure

```text
docker-monitor-mcp/
├── config/
│   ├── settings.py
│   ├── thresholds.py
│   └── notifications.py
├── mcp_server/
│   ├── server.py
│   ├── tools.py
│   ├── resources.py
│   └── prompts.py
├── mcp_client/
│   ├── client.py
│   ├── arguments.py
│   ├── tool_handler.py
│   ├── resource_handler.py
│   └── prompt_handler.py
├── services/
│   └── docker_service.py
├── monitoring/
│   ├── engine.py
│   ├── evaluator.py
│   └── scheduler.py
├── incidents/
│   └── manager.py
├── notifications/
│   ├── manager.py
│   └── providers/
│       ├── base.py
│       ├── console.py
│       └── email.py
├── storage/
│   └── database.py
├── security/
│   └── sanitizer.py
├── utils/
│   ├── log_normalizer.py
│   └── log_analyzer.py
├── tests/
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .gitignore
├── .env.example
├── .env.notifications.example
├── pyproject.toml
├── uv.lock
└── README.md
```

## 5. MCP Capabilities

### MCP Tools

The platform exposes 12 MCP tools.

| Tool | Description |
|---|---|
| list_containers | Discover Docker containers |
| get_container_logs | Retrieve sanitized container logs |
| check_container_health | Retrieve container status and health information |
| get_container_stats | Retrieve resource utilization |
| detect_errors | Analyze application logs |
| get_infrastructure_report | Retrieve the latest monitoring report |
| get_monitoring_summary | Retrieve infrastructure summary |
| get_active_incidents | Retrieve active incidents |
| get_incident_history | Retrieve historical incident events |
| get_monitoring_status | Check monitoring report freshness |
| get_monitoring_thresholds | Retrieve configured monitoring policies |
| get_container_diagnostics | Retrieve stored container diagnostics |

### MCP Resources

| Resource URI | Description |
|---|---|
| monitoring://summary | Latest monitoring summary |
| monitoring://report | Complete infrastructure report |
| monitoring://incidents/active | Active incidents |
| monitoring://thresholds | Monitoring policies |

Dynamic resource template:

```text
monitoring://containers/{container_name}
```

### MCP Prompts

- infrastructure_health_check
- container_troubleshooting
- incident_analysis
- daily_monitoring_report

These prompts provide standardized workflows for AI-assisted infrastructure investigation.

## 6. Monitoring Engine

The monitoring engine continuously evaluates:

- Container operational status.
- Container health checks.
- CPU utilization.
- Memory utilization.
- Container restart activity.
- Application log errors.
- Consecutive monitoring collection failures.

### Default Monitoring Thresholds

| Metric | Warning | Critical |
|---|---:|---:|
| CPU utilization | 80% | 95% |
| Memory utilization | 80% | 90% |
| Restart increase | 3 | 5 |
| Newly detected errors | 1 | 5 |
| Consecutive collection failures | 2 | 5 |

The default monitoring interval is 60 seconds after each completed monitoring cycle.

Monitoring reports are considered stale when their age exceeds 180 seconds.

All thresholds are configurable through environment variables.

## 7. Incident Management

The platform automatically manages incident lifecycle events.

```mermaid
stateDiagram-v2
    [*] --> Normal
    Normal --> Warning: Warning threshold reached
    Normal --> Critical: Critical threshold reached
    Warning --> Critical: Escalation
    Critical --> Warning: De-escalation
    Warning --> Normal: Resolution
    Critical --> Normal: Resolution
```

Supported lifecycle events:

- Opened
- Escalated
- De-escalated
- Resolved

Repeated conditions with unchanged severity do not generate additional lifecycle notifications during normal operation.

Collection failure incidents are tracked separately from infrastructure metric incidents.

## 8. Notification System

The notification system uses a modular provider-based architecture.

```mermaid
flowchart TD
    Incident[Incident Manager] --> Manager[Notification Manager]
    Manager --> Console[Console Provider]
    Manager --> Email[SMTP Email Provider]
```

### Supported Providers

- Console notifications.
- SMTP email notifications.

SMTP notifications are disabled by default.

The email provider has been validated using automated tests with simulated SMTP connections. Actual email delivery requires a configured SMTP server and further validation.

Webhook integration is planned for a future sprint after V2.

## 9. Database and Retention

SQLite provides persistent storage for:

- Monitoring reports.
- Active incidents.
- Incident history.

The database uses atomic transactions to maintain consistency across monitoring reports and incident records.

### Default Retention Policy

| Data | Retention |
|---|---|
| Monitoring reports | 30 days |
| Incident history | 90 days |
| Active incidents | Protected |
| Cleanup interval | 24 hours |

Historical events associated with active incident IDs are protected from automatic cleanup.

Database indexes support retention operations and historical queries.

## 10. Security Architecture

The platform implements the following security controls:

- Non-root application execution.
- Disabled privileged mode for application containers.
- Linux capability restrictions.
- No-new-privileges security configuration.
- Restricted Docker API access through a socket proxy.
- Dedicated internal Docker API network.
- Localhost-only published MCP endpoint.
- Docker socket proxy image digest pinning.
- Runtime credentials excluded from Git.
- Separate SMTP environment configuration.
- Log normalization and sensitive information redaction.

```mermaid
flowchart TD
    Client[MCP Client] -->|127.0.0.1:8001| MCP[MCP Server]
    MCP --> Proxy[Restricted Docker Socket Proxy]
    Scheduler[Monitoring Scheduler] --> Proxy
    Proxy -->|Unix Socket| Docker[Docker Engine]
```

The MCP server and scheduler do not receive direct Docker socket mounts.

The proxy restricts selected Docker API operations. It is not a complete security boundary, and additional authentication and hardening are required before production deployment.

## 11. Deployment

### Prerequisites

- Linux host.
- Docker Engine.
- Docker Compose.
- Git.
- Access to required container image registries.

uv is additionally required when running the custom MCP client directly on the host.

### Prepare Configuration

From the project directory:

```bash
umask 077 && cp -n .env.example .env && chmod 600 .env
```

```bash
umask 077 && cp -n .env.notifications.example .env.notifications && chmod 600 .env.notifications
```

Review the environment configuration before deployment.

### Validate Docker Compose

```bash
docker compose -f docker-compose.yml config --quiet
```

### Build the Application

```bash
docker compose -f docker-compose.yml build mcp-server
```

### Start the Docker Socket Proxy

```bash
docker compose -f docker-compose.yml up -d docker-socket-proxy
```

Verify proxy health:

```bash
docker inspect --format '{{.State.Health.Status}}' mcp-docker-socket-proxy
```

### Initialize the Database

```bash
docker compose -f docker-compose.yml run --rm --no-deps mcp-server python -c "from storage.database import initialize_database; initialize_database()"
```

### Start Application Services

```bash
docker compose -f docker-compose.yml up -d mcp-server monitoring-scheduler
```

### Verify Deployment

```bash
docker compose -f docker-compose.yml ps
```

### MCP Endpoint

```text
http://127.0.0.1:8001/mcp
```

The endpoint is intentionally restricted to localhost.

## 12. Custom MCP Client

Run the custom MCP client from the project directory:

```bash
uv run python -m mcp_client.client
```

Available operations:

```text
1. List and execute tools
2. List static resources
3. List resource templates
4. Read a resource
5. List and retrieve prompts
0. Exit
```

The custom client provides direct MCP interaction without requiring an LLM.

## 13. AI-Assisted Monitoring

V1 supports Goose as an AI assistant using Gemini for inference.

Configure Goose with the Docker Monitoring MCP Streamable HTTP endpoint:

```text
http://127.0.0.1:8001/mcp
```

Example request:

> Assess my Docker infrastructure using the Docker Monitoring MCP tools. Check monitoring freshness, container status, active incidents, and collection failures. Distinguish infrastructure problems from monitoring failures without modifying any containers.

V1 uses external AI inference. Sensitive infrastructure information should not be submitted to external models without appropriate authorization.

## 14. Automated Testing

Execute the regression test suite:

```bash
uv run python -m unittest discover -s tests -v
```

### Validated Test Coverage

| Test category | Tests |
|---|---:|
| Docker service failure handling | 2 |
| SMTP notification provider | 2 |
| Collection failure tracking | 6 |
| Collection incident lifecycle | 1 |
| Database transactions | 2 |
| Database retention | 4 |
| Cleanup scheduling | 3 |
| **Total** | **20** |

All 20 automated tests passed during V1 development.

## 