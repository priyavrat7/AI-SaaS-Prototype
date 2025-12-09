# D1 — Architecture & Implementation Plan

## 1. Problem Statement & Success Criteria
- Deliver a SaaS vertical slice where materials scientists submit structured data (e.g., component ratios, temperature, mixer type) and receive AI-generated process condition suggestions for mixing components A & B.
- Prove the end-to-end flow: UI → API → AI/LM service → surfaced recommendations with provenance and guardrails.
- Provide clear documentation and a 3‑month MVP roadmap that includes intern management.

**Key success criteria**
- Suggestions consistently return within <3 s locally, include confidence/justification, and remain reproducible.
- System is modular enough to swap AI providers, evolve schemas, and deploy to cloud with minimal refactor.
- Interns can onboard within 2 days using documentation + ticketing structure.

## 2. Personas & Core Use Cases
- **R&D Scientist:**            inputs current experiment parameters, needs quick iterative guidance.
- **Process Engineer:**         reviews AI suggestions, exports validated conditions into downstream LIMS/ERP.
- **Internal Admin (future):**  manages configurations, catalogs historical runs, and tunes AI prompts.

Primary flows: create new experiment suggestion, review prior suggestions, and export/share outputs.

## 3. Proposed Tech Stack
- **Front-end:** React + Next.js 14 (App Router) + TypeScript (see `Reasoning/FrontEnd.md`), React Query, Tailwind or Chakra UI, shared Zod schemas for parity with the API.
- **Back-end:** FastAPI + Python 3.11 + SQLModel (see `Reasoning/Backend.md`), Pydantic v2 models, PostgreSQL (SQLite for local dev) with Alembic migrations.
- **AI/LM Layer:** LangChain RunnableSequence with OpenAI GPT‑4o mini as the default provider, Hugging Face inference endpoints as the swap-in, and a deterministic mock adapter for CI/demos (`Reasoning/Model_Integration.md`).
- **Data & Storage:** PostgreSQL for experiment metadata, S3-compatible object store (MinIO locally) for attachments and prompt/audit artifacts.
- **Infra Tooling & Cloud:** Local Docker Compose baseline, GitHub Actions CI, Terraform stubs targeting AWS (ECS Fargate + RDS + S3) with options to extend to GCP/Azure if needed (`Reasoning/Cloud.md`).
- **Observability:** OpenTelemetry traces, structured logs shipped to Loki/Grafana (or CloudWatch/Cloud Logging once deployed), feature flags for gradual rollout.

> Detailed trade-offs for each layer live in the `Reasoning/` folder; this plan summarizes the selected path and how it maps to the deliverables.

## 4. System Overview
The platform is split into three services:
1. **Client app** collects structured inputs, enforces validation, and displays AI outputs with status indicators.
2. **Application API** handles auth (future-ready), persistence, workflow orchestration, and acts as the gateway to AI.
3. **AI Recommendation Service** encapsulates prompt engineering, model selection, guardrails, and caching.

Diagram source: `docs/diagrams/architecture.md` (render via Mermaid CLI or Markdown preview). A fuller “future-state” view with optional extras (Redis, Celery, observability, Terraform) now lives in `docs/diagrams/architecture_foreseen.md` for reference.

```mermaid
graph TD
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
        provider[Model Providers (GPT-4o, HF)]
        cache[Redis / LRU Cache]
    end

    subgraph Data & Storage
        db[(PostgreSQL/SQLite)]
        obj[(S3 / MinIO)]
        audit[(Audit Logs)]
    end

    subgraph Observability
        traces[OpenTelemetry]
        logs[Loki / Grafana]
    end

    ui -->|Form Submit / React Query| fastapi
    ui -->|Schema Types| schema
    schema --> fastapi
    fastapi -->|Persist Experiment| repo
    repo --> db
    fastapi -->|Attachments| obj
    fastapi --> orchestrator
    orchestrator --> tasks
    tasks --> langchain
    langchain --> guardrails
    guardrails --> provider
    langchain --> cache
    langchain --> fastapi
    fastapi -->|Suggestion Response| ui
    fastapi --> audit
    fastapi --> traces
    fastapi --> logs
    langchain --> traces
```

## 5. Component Details
### 5.1 Front-end (Next.js)
- Pages: `/` (landing + quick start), `/experiments/new`, `/experiments/:id`.
- Shared form schema (Zod) mirrored with backend models to keep validation consistent.
- React Query handles API data fetching, caching, and optimistic UI for repeat suggestions.
- UX includes JSON & form modes, inline documentation, and placeholders for attachments.

### 5.2 API Layer (FastAPI)
- Modular routers: `experiments`, `suggestions`, `health`.
- Dependency-injected services (database session, AI client) for testability.
- Background tasks (FastAPI `BackgroundTasks` or Celery in later phase) for long-running AI jobs.
- Response envelopes include metadata (timestamp, model version, intern ownership for auditing).

### 5.3 Data Layer
- SQLModel models: `Experiment`, `Suggestion`, `AuditLog`.
- Migrations handled via Alembic (or SQLModel-based migrations) starting Sprint 2.
- Repository pattern isolates DB logic, enabling an in-memory adapter for unit tests.

### 5.4 AI/LM Service
- LangChain `RunnableSequence`: prompt template → optional retriever (future) → model call → output parser.
- Guardrails via `langchain-guardrails` or custom validation to clamp numeric ranges, enforce units.
- Caching: short-term in Redis (or Python `functools.lru_cache` for prototype) keyed by normalized payload.
- Logging: persist prompts/responses hashed for traceability; mask sensitive info.

### 5.5 Observability & Security
- Structured JSON logs, trace IDs propagated from client (generated via `traceparent` header).
- API keys / OAuth stubbed; initial local auth via simple token to keep focus on slice.
- Secrets stored in `.env` (local) and AWS Secrets Manager once deployed.

### 5.6 Vertical Slice Scope & Demo Narrative
- **Scope:** capture the experiment suggestion loop end-to-end: create experiment → request AI suggestion → review/export.
- **Inputs:** component metadata, environment conditions, mixer parameters, operator notes, optional attachments (stubbed).
- **Operations:** `dry_run=true` routes to deterministic mock adapter for reliable demos while real calls go to GPT-4o mini.
- **Outputs:** suggestion detail includes prompt hash, model version, confidence, guardrail notes, latency, and intern owner for traceability.
- **Exports:** CSV/JSON download button demonstrates integration hooks for future LIMS/ERP connectors without overbuilding.

## 6. Data Flow
1. User fills experiment form → client validates with Zod.
2. Client POSTs to `POST /experiments` (persists metadata) and `POST /experiments/{id}/suggestions`.
3. API normalizes payload, logs audit entry, calls AI service.
4. AI service builds prompt, calls model (real or mock), validates output, returns structured JSON.
5. API stores suggestion result, attaches provenance (model/version/latency), and responds.
6. Client updates UI, displays recommendation plus download/export actions.

## 7. API Contract (initial)
| Method | Endpoint | Purpose | Notes |
| --- | --- | --- | --- |
| GET | `/health` | Liveness/readiness probe | Used by CI + Docker |
| POST | `/experiments` | Create experiment record | Returns experiment ID |
| GET | `/experiments/{id}` | Fetch experiment w/ suggestions | Includes paginated suggestions |
| POST | `/experiments/{id}/suggestions` | Generate new suggestion via AI | Supports `dry_run=true` for mock |
| GET | `/suggestions/{id}` | Retrieve suggestion detail | Contains prompt hash + metadata |

Schemas shared via OpenAPI + generated TypeScript types.

## 8. AI/ML Strategy
- **Phase 1 (Current plan):** LangChain RunnableSequence + OpenAI GPT-4o mini, prompt templates tuned with domain heuristics, Redis/LRU caching, deterministic mock adapter for CI/demos.
- **Phase 2:** Swap provider to Hugging Face inference endpoint or self-hosted instruct model, optionally layer retrieval from historical experiments (LlamaIndex/FAISS) to ground outputs.
- **Guardrails:** numeric range clamps, unit normalization, safety filters, “reject when unsure” fallback prompt, plus schema validation via Pydantic before persisting.
- **Evaluation:** benchmark payload suite with expected ranges, latency/error dashboards, nightly smoke tests that run against both mock and real providers to catch drift.

## 9. Infrastructure & DevOps
- **Local baseline:** Docker Compose orchestrates `web`, `api`, `db`, `redis`, `minio`, and `ai-mock` so contributors satisfy the “mock acceptable” clause without cloud accounts.
- **CI/CD:** GitHub Actions runs lint (ESLint, Ruff), tests (Vitest, Pytest), builds Docker images, and can deploy preview envs (Railway/Render) per PR.
- **Cloud target (AWS-first):** Terraform modules provision VPC, ECS Fargate service for FastAPI, RDS Postgres, S3 buckets, and optional Amplify/Vercel for the Next.js front-end. Secrets flow via AWS Secrets Manager + SSM Parameter Store.
- **Alternatives:** Documented path for GCP (Cloud Run + Cloud SQL + GCS) or Azure (App Service + Azure SQL + Blob) if enterprise constraints require different providers.

## 10. 3-Month MVP Roadmap (6 two-week sprints)
| Sprint | Focus | Lead | Intern A | Intern B | Key Outcomes |
| --- | --- | --- | --- | --- | --- |
| 1 | Foundations: repo scaffolding, schema, mock AI | Candidate | UI form scaffolding | FastAPI boilerplate + tests | Working local flow, CI |
| 2 | Persistence & validation | Candidate | Form validation + UX polish | Database models + migrations | Experiments saved, lint/tests solid |
| 3 | Real AI integration + observability | Candidate | Front-end result views + export | LangChain integration + guardrails | Live model providing suggestions |
| 4 | Scientist feedback loop, analytics | Candidate | Feedback capture UI | Telemetry dashboards | Closed-loop feedback capture |
| 5 | Security & deployment hardening | Candidate | Role-based access UI | IaC + deployment scripts | Staging env on cloud |
| 6 | Pilot readiness & documentation | Candidate | Documentation + onboarding revamp | Automated tests + load checks | MVP handoff package |

Cadence: daily async standups, Mon mentorship 1:1s per intern, Thurs demo/retro. Pair programming twice per sprint.

## 11. Risks & Mitigations
- **AI hallucination or unsafe suggestions:** apply guardrails, include human-in-the-loop review stage, log overrides.
- **Changing data schema from scientists:** adopt versioned schema (JSON Schema + migrations), maintain backward compatibility adapters.
- **Intern bandwidth/experience:** pair them on deliverables, keep task sizes ≤2 days, provide starter templates/tests.
- **Timeline slippage:** track burn-up via Jira/Linear, timebox spikes, keep scope to slice (no multi-tenant features yet).

## 12. Next Steps
1. Render `docs/diagrams/architecture.md` (core slice) and optionally `architecture_foreseen.md` (future-state) to PNG/SVG for reuse in README, slides, and D4 video.
2. Scaffold `web/` (Next.js 14 + TypeScript) and `api/` (FastAPI + SQLModel) with a shared schema package generated from OpenAPI → Zod.
3. Stand up Docker Compose stack (`web`, `api`, `db`, `redis`, `minio`, `ai-mock`) and add smoke tests in CI.
4. Implement LangChain adapter with both OpenAI GPT-4o mini and the deterministic mock; wire guardrails + caching.
5. Flesh out Terraform stubs for AWS (ECS, RDS, S3, Secrets Manager) and document optional GCP/Azure equivalents.

## 13. Supporting References
- `Reasoning/FrontEnd.md` — expanded comparison of React, Next.js, Remix, SvelteKit, and why we selected React + Next.js 14 + TypeScript.
- `Reasoning/Backend.md` — evaluation of FastAPI, Django/DRF, Node stacks, and the rationale for FastAPI + Python 3.11 + SQLModel.
- `Reasoning/Model_Integration.md` — trade-offs between LangChain, Hugging Face, OpenAI SDK, mock adapters, and our chosen integration plan.
- `Reasoning/Cloud.md` — cloud deployment considerations, why we prototype locally with Docker Compose, and how we target AWS (with alternates).