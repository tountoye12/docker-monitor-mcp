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
                    E->>E: Increment failure counter
                    E->>E: Evaluate collection severity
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
                S->>S: Log failure and retain pending history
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
