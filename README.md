# Docker Monitoring MCP

An MCP-based infrastructure monitoring platform for Docker environments, operational issue detection, incident management, and AI-assisted diagnostics.

**Version:** 1.0.0 — Development release  
**Status:** Operational, under active development; not production-ready.

## 1. Project Overview

Docker Monitoring MCP combines traditional infrastructure monitoring with the Model Context Protocol (MCP). Its modular design follows Separation of Concerns (SoC), with monitoring independent of AI inference.

### Objectives

- Continuously monitor Docker infrastructure and detect issues before they contribute to downtime.
- Automate incident detection, escalation and resolution.
- Enable AI-assisted diagnostics through standardized MCP interfaces.
- Maintain historical monitoring and incident data.
- Restrict infrastructure access to monitoring operations.
- Establish a foundation for fully self-hosted AI monitoring.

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
    Scheduler --> Incidents[Incident Manager]
    Scheduler --> DB
    Scheduler --> Notifications[Notification Manager]
    Notifications --> Console[Console Provider]
    Notifications --> Email[SMTP Provider]
    Service --> Proxy[Restricted Docker Socket Proxy]
    Proxy --> Docker[Host Docker Engine]
```

MCP is the central interface for infrastructure diagnostics. The scheduler continues monitoring independently of the AI assistant and external LLM.

### 2.1 Monitoring and AI Interaction Sequence

The sequence diagram illustrates continuous monitoring, incident management, atomic persistence, notifications and AI-assisted diagnostics. The two workflows run independently and may overlap in time.

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant AI as Goose
    participant LLM as Gemini
    participant MCP as MCP Server
    participant DB as SQLite
    participant S as Scheduler
    participant E as Monitoring Engine
    participant I as Incident Manager
    participant N as Notification Manager
    participant D as Docker Service
    participant P as Socket Proxy
    participant H as Docker Engine

    par Continuous monitoring
        loop Every monitoring cycle
            S->>E: Start monitoring cycle
            E->>D: Discover containers
            D->>P: GET container inventory
            P->>H: Read inventory
            H-->>P: Container inventory
            P-->>D: Container inventory
            D-->>E: Container list

            loop Each container and applicable collection type
                E->>D: Collect health, stats or logs
                D->>P: Restricted Docker API request
                P->>H: Read container information

                alt Collection successful
                    H-->>P: Container data
                    P-->>D: Container data
                    D-->>E: Processed data
                    E->>E: Reset failure counter and evaluate thresholds
                else Collection failed
                    D-->>E: Collection error
                    E->>E: Increment failure counter and evaluate severity
                end
            end

            E-->>S: Monitoring report
            S->>I: Evaluate metric and collection incidents

            alt New or changed condition
                I->>I: Open, escalate, de-escalate or resolve
            else Unchanged or unknown condition
                I->>I: Maintain existing incident state
            end

            I-->>S: Active incidents and lifecycle events
            S->>DB: Persist report and incidents atomically

            alt Transaction committed
                DB-->>S: Report ID

                opt Lifecycle events available
                    S->>N: Dispatch incident events
                    N->>N: Console notification

                    opt SMTP enabled
                        N->>N: Attempt email delivery
                    end
                end

                opt Retention cleanup due
                    S->>DB: Delete expired eligible records
                end

            else Transaction failed
                DB-->>S: Error and rollback
                S->>S: Log failure; retain pending history
            end

            S->>S: Wait configured monitoring interval
        end

    and AI-assisted diagnostics on demand
        User->>AI: Request infrastructure assessment
        AI->>MCP: Discover tools
        MCP-->>AI: Tool definitions
        AI->>LLM: Request and available tools
        LLM-->>AI: Select monitoring tools

        loop Required tool calls
            AI->>MCP: Execute selected tool

            alt Stored monitoring data
                MCP->>DB: Retrieve report or incidents
                DB-->>MCP: Monitoring data
            else Live Docker diagnostics
                MCP->>D: Request container diagnostics
                D->>P: Restricted Docker API request
                P->>H: Read container information
                H-->>P: Docker response
                P-->>D: Docker response
                D-->>MCP: Processed data or collection error
            end

            MCP-->>AI: Tool response
            AI->>LLM: Provide tool results
            LLM-->>AI: Further tool request or final analysis
        end

        AI-->>User: Assessment and recommendations
    end
```

- **Monitoring:** The scheduler collects metrics and evaluates thresholds without requiring AI inference.
- **Incident management:** Reports and incident records are committed together before notifications are attempted.
- **AI diagnostics:** Goose invokes MCP tools to retrieve stored reports or live diagnostics. Gemini interprets the results. The custom MCP client can also access MCP directly without an LLM.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Container runtime |
| MCP SDK 1.30.0 / FastMCP | MCP server implementation |
| Docker SDK 7.2.0 | Docker API communication |
| SQLite | Persistent reports and incidents |
| uv | Dependency management |
| Docker Compose | Deployment |
| Docker Socket Proxy | Restricted Docker API access |
| Goose | V1 AI assistant |
| Gemini | V1 external inference |
| unittest | Automated testing |
| SMTP | Email notifications |

Versions reflect the validated V1 container build.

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

### Tools (12)

| Tool | Description |
|---|---|
| `list_containers` | Discover containers |
| `get_container_logs` | Retrieve logs with redaction |
| `check_container_health` | Retrieve status and health |
| `get_container_stats` | Retrieve resource utilization |
| `detect_errors` | Analyze logs |
| `get_infrastructure_report` | Latest monitoring report |
| `get_monitoring_summary` | Infrastructure summary |
| `get_active_incidents` | Active incidents |
| `get_incident_history` | Historical incident events |
| `get_monitoring_status` | Report freshness |
| `get_monitoring_thresholds` | Monitoring policies |
| `get_container_diagnostics` | Stored container diagnostics |

### Resources (4 static, 1 dynamic template)

| URI | Description |
|---|---|
| `monitoring://summary` | Latest summary |
| `monitoring://report` | Complete report |
| `monitoring://incidents/active` | Active incidents |
| `monitoring://thresholds` | Monitoring policies |
| `monitoring://containers/{container_name}` | Dynamic container diagnostics |

### Prompts (4)

- `infrastructure_health_check`
- `container_troubleshooting`
- `incident_analysis`
- `daily_monitoring_report`

The daily report prompt is a reporting workflow, not a dedicated 24-hour aggregation tool.

## 6. Monitoring Engine

The engine evaluates container status, health checks, CPU, memory, restart activity, newly detected log errors and consecutive collection failures.

### Default Monitoring Thresholds

| Metric | Warning | Critical |
|---|---:|---:|
| CPU utilization | 80% | 95% |
| Memory utilization | 80% | 90% |
| Restart increase | 3 | 5 |
| Newly detected errors | 1 | 5 |
| Consecutive collection failures | 2 | 5 |

Thresholds are configurable through environment variables. The default interval is 60 seconds **after** each completed cycle; cycle duration is additional. Reports older than 180 seconds are stale. A fresh report does not guarantee that every collection operation succeeded.

## 7. Incident Management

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

### Incident Lifecycle Events

- Opened
- Escalated
- De-escalated
- Resolved

Unchanged severity does not generate another lifecycle event during normal operation. Unknown or not-applicable evaluations do not automatically resolve incidents.

Collection failures are tracked separately from infrastructure metrics.

## 8. Notification System

```mermaid
flowchart TD
    Scheduler[Scheduler - after database commit] --> Manager[Notification Manager]
    Manager --> Console[Console Provider]
    Manager --> Email[SMTP Email Provider]
```

### Supported Providers

- Console notifications.
- SMTP email notifications.

Console notifications are enabled; SMTP is disabled by default.

SMTP unit tests use simulated connections. Actual email delivery remains unverified.

Webhooks are deferred until after V2 is fully operational.

## 9. Database and Retention

SQLite uses WAL mode and atomic transactions to persist:

- Monitoring reports.
- Active incidents.
- Incident history.

Database indexes support retention and historical queries. Both application containers share a persistent named volume.

### Default Retention Policy

| Data | Default retention |
|---|---|
| Monitoring reports | 30 days |
| Incident history | 90 days |
| Active incidents | Protected |
| Cleanup interval | 24 hours |

Historical events associated with active incident IDs are protected from cleanup.

## 10. Security Architecture

The platform implements the following security controls:

- Non-root application containers; privileged mode disabled.
- All Linux capabilities dropped for application containers; no-new-privileges enabled.
- Restricted Docker API access through a digest-pinned socket proxy on an internal network.
- Only the proxy mounts the Docker socket.
- MCP host port published on localhost only.
- Runtime environment files excluded from Git; SMTP configuration separated.
- Log normalization and best-effort sensitive information redaction.

```mermaid
flowchart TD
    Client[MCP Client] -->|127.0.0.1:8001| MCP[MCP Server]
    MCP --> Proxy[Restricted Docker Socket Proxy]
    Scheduler[Monitoring Scheduler] --> Proxy
    Proxy -->|Unix Socket| Docker[Docker Engine]
```

Selected read restrictions and a blocked POST request were validated. This is not proof that all modification paths are blocked.

The proxy retains sensitive Docker access, and permitted container inspection can expose secrets. MCP authentication and further hardening are required before production deployment.

## 11. Deployment

### Prerequisites

- Linux host.
- Docker Engine.
- Docker Compose.
- Git.
- Access to required container image registries.
- uv, if running the custom MCP client directly on the host.

### Prepare Configuration

From the repository directory, create runtime configuration files without overwriting existing ones:

```bash
umask 077 && cp -n .env.example .env && chmod 600 .env
```

```bash
umask 077 && cp -n .env.notifications.example .env.notifications && chmod 600 .env.notifications
```

Review both files before deployment. Do not commit runtime credentials.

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

Wait until the proxy is healthy.

### Initialize Persistent Storage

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

Transport: MCP Streamable HTTP.

The endpoint is intentionally restricted to localhost.

The server and scheduler share the application image and database volume. Avoid deleting the volume unless intentional data removal is required.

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

The client provides direct MCP interaction without requiring an LLM.

## 13. AI-Assisted Monitoring

V1 uses Goose with Gemini inference.

Configure the Docker Monitoring MCP extension with the Streamable HTTP endpoint:

```text
http://127.0.0.1:8001/mcp
```

Start Goose:

```bash
goose session
```

### Example Infrastructure Assessment

> Using only the Docker Monitoring MCP tools, assess my infrastructure. Check monitoring freshness, container status, active incidents and collection failures. Distinguish infrastructure problems from monitoring failures. Do not modify any containers.

V1 uses external inference. Do not submit sensitive infrastructure data to external models without authorization.

Redaction is not a guarantee of confidentiality. AI classifications should be verified against monitoring evidence.

## 14. Automated Testing

Execute the regression test suite:

```bash
uv run python -m unittest discover -s tests -v
```

### Validated Test Coverage

| Test category | Tests |
|---|---:|
| Docker service failure handling | 2 |
| SMTP provider | 2 |
| Collection failure tracking | 6 |
| Collection incident lifecycle | 1 |
| Database transactions | 2 |
| Database retention | 4 |
| Cleanup scheduling | 3 |
| **Total** | **20** |

All 20 tests passed during V1 development.

SMTP and Docker failure tests use mocks and do not establish live delivery or timeout guarantees.

## 15. V1 Deployment Validation

The platform has been deployed and validated on a CentOS Stream 9 VPS.

Validated capabilities include:

- Containerized MCP server and scheduler.
- Restricted Docker API communication and shared persistent SQLite storage.
- MCP tool, resource and prompt discovery.
- Custom MCP client and Goose integration.
- Monitoring of 14 containers during validation.
- Live collection failure detection.
- Warning-to-critical incident escalation.
- Localhost port binding.
- Selected Docker API access restrictions, including HTTP 403 for a tested stop request.

The deployment reported 11 critical collection incidents after repeated log retrieval failures. These incidents indicate missing log visibility, not proof that the monitored applications failed.

## 16. Known Limitations

V1 is a functional development release, not production-ready.

Outstanding limitations include:

- Docker log retrieval failures remain unresolved on the deployment host.
- Potential feedback loops when monitoring the scheduler's own logs.
- Collection failure counters and restart/log baselines reset on process restart.
- No durable notification queue or automatic retries.
- Actual SMTP delivery remains unverified.
- Sequential collection can extend cycle duration.
- Socket timeouts are not hard cycle deadlines.
- Further Docker socket proxy hardening is required.
- MCP authentication and authorization require further implementation.
- Log redaction cannot guarantee removal of all secrets.
- Docker CPU usage can exceed 100% on multicore systems.
- Database cleanup scheduling resets on restart.
- Single-host monitoring architecture.
- External LLM dependency for AI diagnostics.

## 17. Development Roadmap

### V1 — Containerized MCP Monitoring Platform

**Status:** Operational development release.

- MCP server implementation.
- Custom MCP client.
- Continuous Docker monitoring.
- Incident lifecycle management.
- Persistent database storage.
- Modular notification architecture.
- Docker Compose deployment.
- Restricted Docker API access.
- Goose and Gemini integration.

### V2 — Fully Local and Self-Hosted AI Platform

**Status:** Planned.

Planned capabilities:

- Local LLM inference.
- Custom AI assistant.
- Custom AI orchestration layer.
- MCP-based tool execution and context retrieval.
- Multi-host Docker infrastructure monitoring.
- Secure remote host communication.
- Host-aware metrics and incident management.
- Elimination of external AI API dependencies.
- Fully self-hosted deployment.

MCP remains central to the architecture.

### Future Sprint — Extended Integrations

To be implemented only after V2 is fully operational:

- Generic webhook notification provider.
- n8n workflow integration.
- Potential Slack and Microsoft Teams integration adapters.
- Advanced notification workflows.

### Project Evolution

```mermaid
flowchart LR
    V1["V1: Containerized MCP Monitoring"]
    V2["V2: Fully Local AI Platform"]
    Future["Future Sprint: Extended Integrations"]

    V1 --> V2
    V2 --> Future

    V1 --- A["Goose + Gemini"]
    V1 --- B["Single-host monitoring"]

    V2 --- C["Local LLM"]
    V2 --- D["Custom AI assistant"]
    V2 --- E["Multi-host monitoring"]

    Future --- F["Webhooks"]
    Future --- G["n8n"]
    Future --- H["Notification workflows"]

    style V1 fill:#166534,color:#fff
    style V2 fill:#1d4ed8,color:#fff
    style Future fill:#475569,color:#fff
```

## 18. Project Philosophy

The project follows the following engineering principles:

- Separation of Concerns.
- Principle of Least Privilege.
- Modular architecture.
- Configuration-driven deployment.
- Reproducible dependency management.
- Automated regression testing.
- Infrastructure observability.
- Local-first AI architecture.

The long-term objective is to provide organizations with an independent, extensible and self-hosted AI-assisted infrastructure monitoring platform.
