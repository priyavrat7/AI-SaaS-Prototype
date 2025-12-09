```mermaid
graph TD
    %% Dotted edges denote compile-time/shared assets rather than runtime calls.
    subgraph Client
        ui[Next.js 14 UI]
        schema[Shared Zod Schema]
    end

    subgraph API Layer
        fastapi[FastAPI Gateway]
        orchestrator[Workflow Orchestrator]
        repo[SQLModel Repositories]
        tasks[Background Tasks / Celery]
    end

    subgraph AI Service
        langchain[LangChain RunnableSequence]
        guardrails[Guardrails + Validators]
        provider["Model Providers (GPT-4o mini / HF)"]
        mock[Deterministic Mock Adapter]
    end

    subgraph Data & Storage
        db[(PostgreSQL / SQLite)]
        minio[(S3 / MinIO Bucket)]
        audit[(Audit Logs)]
        redis[(Redis Cache)]
    end

    subgraph Observability
        traces[OpenTelemetry]
        logs[Loki / Grafana]
    end

    subgraph Local Dev & Infra
        compose[Docker Compose / Terraform]
    end

    ui -->|Form Submit / React Query| fastapi
    ui -. Type Imports .-> schema
    fastapi -. Payload Validation .-> schema
    fastapi -->|Persist Experiment| repo
    repo -->|ORM Writes| db
    fastapi -->|Attachments| minio
    fastapi -->|Session Cache| redis
    redis -->|Session Reads| fastapi
    fastapi -->|Dispatch Workflow| orchestrator
    orchestrator -->|Enqueue Job| tasks
    tasks -->|Invoke Runnable| langchain
    langchain -->|Validate Output| guardrails
    guardrails -->|LLM Call| provider
    langchain -->|Deterministic Stub| mock
    langchain -->|Cache Embeddings| redis
    redis -->|Cache Hits| langchain
    langchain -->|Return Suggestion| fastapi
    fastapi -->|Suggestion Response| ui
    fastapi -->|Immutable Log| audit
    fastapi -->|Emit Spans| traces
    fastapi -->|Structured Logs| logs
    langchain -->|LLM Spans| traces
    langchain -->|RAG Logs| logs
    tasks -->|Worker Logs| logs
    orchestrator -->|Job Events| logs
    ui -->|Web Vitals| traces
    compose -->|Provision UI| ui
    compose -->|Provision API| fastapi
    compose -->|Provision AI| langchain
    compose -->|Provision DB| db
    compose -->|Provision Storage| minio
    compose -->|Provision Cache| redis
    compose -->|Provision Observability| traces
    compose -->|Provision Observability| logs

    classDef library fill:#fffbe6,stroke:#d4a514,stroke-dasharray: 5 5;
    classDef infra fill:#eef5ff,stroke:#4a6cc9,stroke-width:2px;
    class schema library;
    class compose infra;
```
