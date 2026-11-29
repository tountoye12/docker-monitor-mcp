# Docker Monitoring MCP

An MCP-based infrastructure monitoring platform designed to monitor Docker environments, detect operational issues, manage incidents, and enable AI-assisted infrastructure diagnostics.

**Version:** 1.0.0 — Development Release

**Status:** Operational — Under active development

## Table of Contents

- [1. Project Overview](#1-project-overview)
- [2. System Architecture](#2-system-architecture)
- [3. Technology Stack](#3-technology-stack)
- [4. Project Structure](#4-project-structure)
- [5. MCP Capabilities](#5-mcp-capabilities)
- [6. Monitoring Engine](#6-monitoring-engine)
- [7. Incident Management](#7-incident-management)
- [8. Notification System](#8-notification-system)
- [9. Database and Retention](#9-database-and-retention)
- [10. Security Architecture](#10-security-architecture)
- [11. Deployment](#11-deployment)
- [12. Custom MCP Client](#12-custom-mcp-client)
- [13. AI-Assisted Monitoring](#13-ai-assisted-monitoring)
- [14. Automated Testing](#14-automated-testing)
- [15. V1 Deployment Validation](#15-v1-deployment-validation)
- [16. Known Limitations](#16-known-limitations)
- [17. Development Roadmap](#17-development-roadmap)
- [18. Project Philosophy](#18-project-philosophy)

---

## 1. Project Overview

Docker Monitoring MCP combines traditional infrastructure monitoring with the Model Context Protocol (MCP), enabling AI assistants to interact with infrastructure monitoring data through a standardized interface.

The platform is designed around modularity, security, extensibility, and Separation of Concerns (SoC).

### Project Objectives

- Enable continuous Docker infrastructure monitoring.
- Detect operational issues before they contribute to downtime.
- Automate incident detection, escalation, and resolution.
- Provide AI-assisted infrastructure troubleshooting.
- Maintain historical monitoring and incident data.
- Restrict infrastructure access to monitoring operations.
- Establish a foundation for fully self-hosted AI infrastructure monitoring.

### Key Features

| Feature | Status |
|---|---|
| MCP Server | Implemented |
| Custom MCP Client | Implemented |
| Continuous Docker Monitoring | Implemented |
| Incident Lifecycle Management | Implemented |
| Persistent SQLite Storage | Implemented |
| Database Retention | Implemented |
| Console Notifications | Implemented |
| SMTP Notifications | Implemented, live delivery pending |
| Restricted Docker API Access | Implemented |
| Docker Compose Deployment | Implemented |
| AI-Assisted Diagnostics | Implemented |
| Local LLM Integration | Planned for V2 |
| Multi-Host Monitoring | Planned for V2 |
| Webhook Integration | Future Sprint |

---

## 2. System Architecture

### 2.1 High-Level Architecture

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

    style MCP fill:#1d4ed8,color:#fff
    style DB fill:#475569,color:#fff
    style Scheduler fill:#166534,color:#fff
    style Proxy fill:#92400e,color:#fff
```

MCP serves as the central interface between infrastructure monitoring capabilities and AI assistants.

The monitoring scheduler operates independently of the AI model, ensuring that infrastructure monitoring continues even when AI services are unavailable.

### 2.2 Continuous Monitoring Sequence Diagram

The monitoring scheduler discovers containers, collects operational metrics, evaluates thresholds, and tracks collection failures.

```mermaid
sequenceDiagram
    autonumber
    participant S as Scheduler
    participant E as Engine
    participant D as Docker Service
    participant P as Socket Proxy
    participant H as Docker Engine

    S->>E: Start monitoring cycle
    E->>D: Discover containers
    D->>P: Request inventory
    P->>H: Read containers
    H-->>P: Container list
    P-->>D: Container list
    D-->>E: Container list

    loop Each container
        E->>D: Collect applicable metrics
        D->>P: Request container data
        P->>H: Read container data

        alt Collection successful
            H-->>P: Container data
            P-->>D: Container data
            D-->>E: Processed metrics
            E->>E: Evaluate thresholds
            E->>E: Reset relevant failure counter
        else Collection failed
            D-->>E: Collection error
            E->>E: Increment failure counter
            E->>E: Evaluate failure severity
        end
    end

    E-->>S: Monitoring report
```

The monitoring engine distinguishes between infrastructure metric violations and failures to collect monitoring information.

### 2.3 Incident Management Sequence Diagram

The scheduler processes monitoring results, manages incident lifecycle events, and persists monitoring information before dispatching notifications.

```mermaid
sequenceDiagram
    autonumber
    participant S as Scheduler
    participant I as Incident Manager
    participant DB as SQLite
    participant N as Notifications

    S->>I: Evaluate monitoring report

    alt New incident
        I->>I: Open incident
    else Severity changed
        I->>I: Escalate or de-escalate
    else Condition recovered
        I->>I: Resolve incident
    else Unchanged or unknown
        I->>I: Maintain incident state
    end

    I-->>S: Incidents and events
    S->>DB: Persist report and incidents

    alt Transaction committed
        DB-->>S: Report ID

        opt Incident events available
            S->>N: Dispatch notifications
            N->>N: Console notification

            opt SMTP enabled
                N->>N: Attempt email delivery
            end
        end

        opt Retention cleanup due
            S->>DB: Remove expired records
        end

    else Transaction failed
        DB-->>S: Rollback and error
        S->>S: Retain pending history
    end

    S->>S: Wait monitoring interval
```

Monitoring reports, active incidents, and incident history are persisted atomically before notification delivery is attempted.

### 2.4 AI-Assisted Diagnostics Sequence Diagram

The AI assistant communicates with the MCP server to retrieve infrastructure monitoring information and perform on-demand diagnostics.

```mermaid
sequenceDiagram
    autonumber
    actor U as User
    participant G as Goose
    participant L as Gemini
    participant M as MCP Server
    participant DB as SQLite
    participant D as Docker Service

    U->>G: Request assessment
    G->>M: Discover tools
    M-->>G: Tool definitions
    G->>L: Request and tools
    L-->>G: Select tools

    loop Required tool calls
        G->>M: Execute MCP tool

        alt Stored monitoring data
            M->>DB: Retrieve reports or incidents
            DB-->>M: Monitoring data
        else Live diagnostics
            M->>D: Request container data
            Note over D: Restricted socket proxy
            D-->>M: Diagnostic data or error
        end

        M-->>G: Tool results
        G->>L: Provide results
        L-->>G: Analysis or further tool request
    end

    G-->>U: Assessment and recommendations
```

The AI assistant does not replace the monitoring engine. It provides an additional intelligence layer for interpreting infrastructure information.

### 2.5 Separation of Concerns

| Component | Responsibility |
|---|---|
| MCP Server | Expose monitoring capabilities |
| MCP Client | Direct MCP interaction |
| Docker Service | Docker API communication |
| Monitoring Engine | Data collection and evaluation |
| Monitoring Scheduler | Continuous monitoring orchestration |
| Incident Manager | Incident lifecycle management |
| Storage Layer | Persistent monitoring data |
| Notification Manager | Notification orchestration |
| Security Layer | Sensitive information redaction |
| Docker Socket Proxy | Restricted Docker API access |
| AI Assistant | Infrastructure analysis and recommendations |

Each component has a defined responsibility and can be maintained independently.

Continuous monitoring and AI-assisted diagnostics operate independently and may overlap in time.

---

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

Dependency versions reflect the validated V1 container build.

---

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

---

## 5. MCP Capabilities

The platform implements the three primary MCP capabilities: tools, resources, and prompts.

```mermaid
flowchart TD
    Client[MCP Client] <--> Server[MCP Server]

    Server --> Tools[12 Tools]
    Server --> Resources[4 Static Resources]
    Server --> Templates[1 Resource Template]
    Server --> Prompts[4 Prompts]

    Tools --> A[Execute Monitoring Operations]
    Resources --> B[Retrieve Monitoring Context]
    Templates --> C[Container-Specific Context]
    Prompts --> D[Standardized Diagnostic Workflows]

    style Server fill:#1d4ed8,color:#fff
```

### MCP Tools

The platform exposes 12 MCP tools.

| Tool | Description |
|---|---|
| `list_containers` | Discover Docker containers |
| `get_container_logs` | Retrieve logs with sensitive information redaction |
| `check_container_health` | Retrieve container status and health information |
| `get_container_stats` | Retrieve resource utilization |
| `detect_errors` | Analyze application logs |
| `get_infrastructure_report` | Retrieve the latest monitoring report |
| `get_monitoring_summary` | Retrieve infrastructure summary |
| `get_active_incidents` | Retrieve active incidents |
| `get_incident_history` | Retrieve historical incident events |
| `get_monitoring_status` | Check monitoring report freshness |
| `get_monitoring_thresholds` | Retrieve configured monitoring policies |
| `get_container_diagnostics` | Retrieve stored container diagnostics |

### MCP Resources

| Resource URI | Description |
|---|---|
| `monitoring://summary` | Latest monitoring summary |
| `monitoring://report` | Complete infrastructure report |
| `monitoring://incidents/active` | Active incidents |
| `monitoring://thresholds` | Monitoring policies |

### Dynamic Resource Template

```text
monitoring://containers/{container_name}
```

Provides container-specific monitoring information.

### MCP Prompts

| Prompt | Purpose |
|---|---|
| `infrastructure_health_check` | Infrastructure health assessment |
| `container_troubleshooting` | Container-specific investigation |
| `incident_analysis` | Incident investigation |
| `daily_monitoring_report` | Standardized monitoring report |

These prompts provide standardized workflows for AI-assisted infrastructure investigation.

The daily monitoring report prompt does not implement a dedicated 24-hour aggregation operation.

---

## 6. Monitoring Engine

The monitoring engine continuously evaluates:

- Container operational status.
- Container health checks.
- CPU utilization.
- Memory utilization.
- Container restart activity.
- Application log errors.
- Consecutive monitoring collection failures.

### Monitoring Workflow

```mermaid
flowchart TD
    A[Discover Containers] --> B[Collect Health Information]
    B --> C{Container Running?}
    C -->|Yes| D[Collect CPU and Memory]
    D --> E[Analyze Container Logs]
    C -->|No| F[Evaluate Available Data]
    E --> F
    F --> G[Evaluate Collection Failures]
    G --> H[Calculate Overall Severity]
    H --> I[Generate Monitoring Report]
    I --> J[Process Incidents]
    J --> K[(Persist Results)]
    K --> L[Dispatch Notifications]
    L --> M[Wait Monitoring Interval]
    M --> A
```

### Default Monitoring Thresholds

| Metric | Warning | Critical |
|---|---:|---:|
| CPU utilization | 80% | 95% |
| Memory utilization | 80% | 90% |
| Restart increase | 3 | 5 |
| Newly detected errors | 1 | 5 |
| Consecutive collection failures | 2 | 5 |

### Monitoring Configuration

| Setting | Default |
|---|---:|
| Monitoring interval | 60 seconds |
| Report stale threshold | 180 seconds |
| Docker API timeout | 10 seconds |

The monitoring interval begins after each completed monitoring cycle. Actual cycle frequency depends on collection duration.

All monitoring thresholds are configurable through environment variables.

### Collection Failure Tracking

Collection failures are tracked independently for:

- Health information.
- Resource statistics.
- Log analysis.

| Consecutive failures | Severity |
|---|---|
| 0 | Normal |
| 1 | Unknown |
| 2–4 | Warning |
| 5 or more | Critical |

Successful collection resets the corresponding failure counter.

A critical collection incident indicates a loss of monitoring visibility and does not necessarily mean that the monitored application has failed.

A fresh monitoring report does not guarantee that all collection operations succeeded.

---

## 7. Incident Management

The platform automatically manages incident lifecycle events.

### Incident Lifecycle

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

### Supported Lifecycle Events

| Event | Description |
|---|---|
| Opened | A new incident is detected |
| Escalated | Severity increases |
| De-escalated | Severity decreases |
| Resolved | The monitored condition returns to normal |

Repeated conditions with unchanged severity do not generate additional lifecycle events during normal operation.

Unknown or not-applicable evaluations do not automatically resolve existing incidents.

Collection failure incidents are tracked separately from infrastructure metric incidents.

Active incidents are restored from persistent storage when the scheduler restarts.

---

## 8. Notification System

The notification system uses a modular provider-based architecture.

```mermaid
flowchart TD
    Incident[Incident Manager] --> Scheduler[Monitoring Scheduler]
    Scheduler --> DB[(Database Commit)]
    DB --> Manager[Notification Manager]

    Manager --> Console[Console Provider]
    Manager --> Email[SMTP Email Provider]

    Console --> Logs[Application Logs]
    Email --> SMTP[SMTP Server]

    style Manager fill:#1d4ed8,color:#fff
```

### Supported Providers

- Console notifications.
- SMTP email notifications.

Console notifications are enabled by default.

SMTP notifications are disabled by default.

### Notification Configuration

SMTP configuration is maintained separately from the general application environment.

```text
.env.notifications
```

The configuration template is available in:

```text
.env.notifications.example
```

The email provider has been validated using automated tests with simulated SMTP connections.

Actual email delivery requires a configured SMTP server and further validation.

Notifications are attempted after monitoring data has been successfully persisted.

Webhook integration is planned for a future sprint after V2.

---

## 9. Database and Retention

SQLite provides persistent storage for:

- Monitoring reports.
- Active incidents.
- Incident history.

### Database Architecture

```mermaid
erDiagram
    MONITORING_REPORTS {
        integer id PK
        text started_at
        text completed_at
        real duration_seconds
        text report_data
    }

    ACTIVE_INCIDENTS {
        text incident_id PK
        text container_id
        text container_name
        text metric
        text severity
        text incident_data
    }

    INCIDENT_HISTORY {
        integer id PK
        text incident_id
        text event
        text timestamp
        text incident_data
    }
```

The tables are logically related through monitoring cycles and incident identifiers. The diagram does not imply enforced foreign key relationships.

### Database Reliability

- SQLite Write-Ahead Logging (WAL).
- Atomic monitoring cycle persistence.
- Transaction rollback on persistence failure.
- Persistent Docker named volume.
- Database indexes for historical queries and retention operations.

### Default Retention Policy

| Data | Retention |
|---|---|
| Monitoring reports | 30 days |
| Incident history | 90 days |
| Active incidents | Protected |
| Cleanup interval | 24 hours |

Historical events associated with active incident IDs are protected from automatic cleanup.

The MCP server and monitoring scheduler share the same persistent database volume.

---

## 10. Security Architecture

The platform follows the Principle of Least Privilege.

### Implemented Security Controls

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
- Log normalization and best-effort sensitive information redaction.

### Security Architecture Diagram

```mermaid
flowchart TD
    Client[MCP Clients]

    subgraph Host[Linux Docker Host]
        MCP[MCP Server - Non-root]
        Scheduler[Scheduler - Non-root]

        subgraph Internal[Internal Docker API Network]
            Proxy[Restricted Socket Proxy]
        end

        Docker[Docker Engine]
        DB[(Persistent SQLite Volume)]

        MCP --> Proxy
        Scheduler --> Proxy
        Proxy -->|Unix Socket| Docker
        MCP --> DB
        Scheduler --> DB
    end

    Client -->|127.0.0.1:8001| MCP

    style Proxy fill:#92400e,color:#fff
    style MCP fill:#1d4ed8,color:#fff
    style Scheduler fill:#166534,color:#fff
```

The MCP server and scheduler do not receive direct Docker socket mounts.

### Docker API Access Policy

| Operation | Policy |
|---|---|
| Container discovery | Allowed |
| Container inspection | Allowed |
| Container statistics | Allowed |
| Container log retrieval | Allowed |
| Docker API ping | Allowed |
| Docker version information | Allowed |
| Container modification requests | Restricted |
| Container execution | Restricted |
| Image management | Restricted |
| Volume management | Restricted |
| Network management | Restricted |

Selected read restrictions and a blocked POST request were validated.

The socket proxy is not a complete security boundary. Permitted inspection operations may expose sensitive container information.

Additional authentication, authorization, and proxy hardening are required before production deployment.

---

## 11. Deployment

### Prerequisites

- Linux host.
- Docker Engine.
- Docker Compose.
- Git.
- Access to required container image registries.

uv is additionally required when running the custom MCP client directly on the host.

### Deployment Architecture

```mermaid
flowchart TD
    Git[Git Repository] --> Build[Docker Image Build]
    Build --> Image[Shared Application Image]

    Image --> MCP[MCP Server Container]
    Image --> Scheduler[Monitoring Scheduler Container]

    MCP --> Volume[(Monitoring Data Volume)]
    Scheduler --> Volume

    MCP --> Proxy[Docker Socket Proxy]
    Scheduler --> Proxy

    Proxy --> Docker[Host Docker Engine]
```

### Prepare Configuration

From the project directory:

```bash
umask 077 && cp -n .env.example .env && chmod 600 .env
```

```bash
umask 077 && cp -n .env.notifications.example .env.notifications && chmod 600 .env.notifications
```

Review the environment configuration before deployment.

Never commit runtime environment files containing credentials.

### Validate Docker Compose

```bash
docker compose -f docker-compose.yml config --quiet
```

### Build the Application

```bash
docker compose -f docker-compose.yml build mcp-server
```

The MCP server and monitoring scheduler use the same application image.

### Start the Docker Socket Proxy

```bash
docker compose -f docker-compose.yml up -d docker-socket-proxy
```

Verify proxy health:

```bash
docker inspect --format '{{.State.Health.Status}}' mcp-docker-socket-proxy
```

Expected result:

```text
healthy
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

### Running Services

| Container | Responsibility |
|---|---|
| `mcp-monitor-server` | MCP server |
| `mcp-monitor-scheduler` | Continuous monitoring |
| `mcp-docker-socket-proxy` | Restricted Docker API access |

### MCP Endpoint

```text
http://127.0.0.1:8001/mcp
```

**Transport:** MCP Streamable HTTP.

The endpoint is intentionally restricted to localhost.

### View Application Logs

```bash
docker compose -f docker-compose.yml logs --tail 50 mcp-server
```

```bash
docker compose -f docker-compose.yml logs --tail 50 monitoring-scheduler
```

### Stop Application Services

```bash
docker compose -f docker-compose.yml stop
```

Persistent monitoring data remains available in the named volume.

Avoid deleting the volume unless intentional data removal is required.

---

## 12. Custom MCP Client

The project includes a custom MCP client that communicates directly with the MCP server without requiring an LLM.

### Client Architecture

```mermaid
flowchart TD
    User[User] --> Client[Custom MCP Client]
    Client --> Menu[Interactive Menu]

    Menu --> Tools[Tool Handler]
    Menu --> Resources[Resource Handler]
    Menu --> Prompts[Prompt Handler]

    Tools --> Session[MCP Client Session]
    Resources --> Session
    Prompts --> Session

    Session <-->|Streamable HTTP| Server[MCP Server]
```

### Start the Client

```bash
uv run python -m mcp_client.client
```

### Available Operations

```text
=========== MCP CLIENT ===========

1. List and execute tools
2. List static resources
3. List resource templates
4. Read a resource
5. List and retrieve prompts
0. Exit

==================================
```

### Client Capabilities

- Dynamic MCP tool discovery.
- Interactive tool argument collection.
- Tool execution.
- Resource discovery and retrieval.
- Resource template discovery.
- Prompt discovery and retrieval.

The custom MCP client provides direct infrastructure monitoring access independently of external AI services.

---

## 13. AI-Assisted Monitoring

V1 supports Goose as an AI assistant using Gemini for inference.

### AI Integration Architecture

```mermaid
flowchart LR
    User[User] <--> Goose[Goose]
    Goose <--> Gemini[Gemini LLM]
    Goose <-->|MCP| Server[MCP Server]
    Server --> Data[Monitoring Data]

    style Server fill:#1d4ed8,color:#fff
```

### Goose Configuration

Configure Goose with the Docker Monitoring MCP Streamable HTTP endpoint:

```text
http://127.0.0.1:8001/mcp
```

### Start Goose

```bash
goose session
```

### Example Infrastructure Assessment

> Assess my Docker infrastructure using the Docker Monitoring MCP tools. Check monitoring freshness, container status, active incidents, and collection failures. Distinguish infrastructure problems from monitoring failures without modifying any containers.

### Example Use Cases

- Infrastructure health assessments.
- Container troubleshooting.
- Resource utilization analysis.
- Incident investigation.
- Monitoring failure identification.
- Infrastructure reporting.
- Operational recommendations.

V1 uses external AI inference.

Sensitive infrastructure information should not be submitted to external models without appropriate authorization.

Log redaction does not guarantee removal of all sensitive information.

AI-generated recommendations and incident classifications should be verified against monitoring evidence.

---

## 14. Automated Testing

The project includes automated regression tests for critical application components.

### Execute the Test Suite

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

### Testing Objectives

- Validate collection failure handling.
- Validate incident escalation and resolution.
- Validate atomic database transactions.
- Validate transaction rollback.
- Validate database retention policies.
- Validate cleanup scheduling.
- Validate SMTP provider behavior.

SMTP and Docker failure tests use simulated dependencies and do not establish actual email delivery or hard timeout guarantees.

---

## 15. V1 Deployment Validation

The platform has been deployed and validated on a CentOS Stream 9 VPS.

### Validated Capabilities

| Capability | Result |
|---|---|
| Application image build | Passed |
| Docker Compose deployment | Passed |
| Docker socket proxy connectivity | Passed |
| Proxy health check | Passed |
| Shared SQLite storage | Passed |
| MCP tool discovery | Passed |
| MCP resource discovery | Passed |
| MCP prompt discovery | Passed |
| Custom MCP client | Passed |
| Goose AI integration | Passed |
| Continuous monitoring | Passed |
| Collection failure detection | Passed |
| Warning-to-critical escalation | Passed |
| Localhost port binding | Passed |
| Selected Docker API restrictions | Passed |
| Automated regression tests | 20 passed |

### Observed Infrastructure Monitoring Results

During live validation:

- 14 Docker containers were discovered.
- 3 monitoring platform containers reported normal severity.
- 11 containers experienced persistent log collection failures.
- Collection incidents escalated from warning to critical.
- Repeated collection failures maintained existing active incidents rather than opening a new incident on every cycle.
- Monitoring reports continued to be generated.
- Goose successfully retrieved and interpreted monitoring information through MCP.

These observations demonstrate the collection failure detection and incident escalation capabilities.

They do not establish that the monitored applications were failing. Missing log visibility limits the completeness of infrastructure assessments.

### Docker API Security Validation

A modification request targeting a nonexistent container returned:

```text
POST status: 403
```

This confirms that the tested modification request was blocked by the proxy.

It does not establish that every possible modification operation is blocked.

---

## 16. Known Limitations

V1 is a functional development release and is not yet production-ready.

Outstanding limitations include:

### Monitoring

- Docker log retrieval failures observed on the deployment host remain unresolved.
- Potential monitoring feedback loops when analyzing the scheduler's own logs.
- Collection failure counters are maintained in memory.
- Restart and log analysis baselines reset after application restart.
- Sequential monitoring operations may increase monitoring cycle duration.
- Docker API socket timeouts are not hard monitoring cycle deadlines.
- Docker CPU utilization may exceed 100% on multicore systems.
- Single-host monitoring architecture.

### Notifications

- No durable notification delivery queue.
- No automatic notification retries.
- SMTP delivery has not been validated against a real mail server.

### Security

- Additional Docker socket proxy hardening is required.
- MCP authentication and authorization require further implementation.
- Log sanitization does not guarantee removal of all sensitive information.
- Permitted Docker inspection operations may expose sensitive information.

### Storage

- Database cleanup scheduling resets after application restart.
- Additional backup and recovery validation is required.

### Artificial Intelligence

- V1 depends on an external LLM for AI-assisted diagnostics.
- AI-generated recommendations require verification.
- External inference introduces privacy and availability considerations.

---

## 17. Development Roadmap

### Project Evolution

```mermaid
flowchart LR
    V1[V1 - MCP Monitoring]
    V2[V2 - Local AI Platform]
    V3[Future Integrations]

    V1 --> V2
    V2 --> V3

    style V1 fill:#166534,color:#fff
    style V2 fill:#1d4ed8,color:#fff
    style V3 fill:#475569,color:#fff
```

### V1 — Containerized MCP Monitoring Platform

**Status:** Operational development release.

- [x] MCP server implementation.
- [x] Custom MCP client.
- [x] Docker service layer.
- [x] Continuous monitoring engine.
- [x] Monitoring scheduler.
- [x] Incident lifecycle management.
- [x] Collection failure tracking.
- [x] SQLite persistence.
- [x] Database retention.
- [x] Modular notification architecture.
- [x] Automated regression tests.
- [x] Docker Compose deployment.
- [x] Restricted Docker API access.
- [x] Goose and Gemini integration.
- [x] Live infrastructure monitoring validation.

### V2 — Fully Local and Self-Hosted AI Platform

**Status:** Planned.

- [ ] Local LLM inference.
- [ ] Custom AI assistant.
- [ ] Custom AI orchestration layer.
- [ ] MCP-based tool execution.
- [ ] MCP-based context retrieval.
- [ ] Multi-host Docker infrastructure monitoring.
- [ ] Centralized host inventory.
- [ ] Secure remote host communication.
- [ ] Host-aware metrics and incidents.
- [ ] Elimination of external AI API dependencies.
- [ ] Fully self-hosted deployment.

### Proposed V2 Architecture

```mermaid
flowchart TD
    User[User] <--> Assistant[Custom AI Assistant]
    Assistant <--> LLM[Local LLM]
    Assistant <--> Client[Custom MCP Client]

    Client <-->|MCP| Server[Central MCP Server]

    Server --> Storage[(Monitoring Database)]
    Server --> Monitoring[Monitoring Services]

    Monitoring --> Inventory[Host Inventory]
    Inventory --> Access[Secure Host Communication]

    Access --> Host1[Docker Host 1]
    Access --> Host2[Docker Host 2]
    Access --> Host3[Docker Host N]

    style LLM fill:#166534,color:#fff
    style Server fill:#1d4ed8,color:#fff
```

This is a conceptual target architecture. The final local inference runtime, communication mechanisms, storage design, and security controls will be determined during V2 development.

MCP will remain the central infrastructure communication protocol.

### Future Sprint — Extended Integrations

To be implemented after V2 is fully operational:

- [ ] Generic webhook notification provider.
- [ ] n8n workflow integration.
- [ ] Potential Slack integration.
- [ ] Potential Microsoft Teams integration.
- [ ] Advanced notification workflows.

Webhook and n8n integration are intentionally deferred until the fully local V2 platform is operational.

---

## 18. Project Philosophy

The project follows the following engineering principles:

- Separation of Concerns.
- Principle of Least Privilege.
- Modular architecture.
- Configuration-driven deployment.
- Reproducible dependency management.
- Automated regression testing.
- Infrastructure observability.
- Failure-aware monitoring.
- Local-first AI architecture.
- Vendor independence.

The long-term objective is to provide organizations with an independent, extensible, and self-hosted AI-assisted infrastructure monitoring platform.

---

**Docker Monitoring MCP**

Building intelligent, secure, and independent infrastructure monitoring through the Model Context Protocol.
