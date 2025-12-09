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

## 3. Proposed Tech Stack (Vertical Slice Scope)
- **Front-end:** React + Next.js 14 (App Router) + TypeScript (see `Reasoning/FrontEnd.md`), React Query, Tailwind or Chakra UI, shared Zod schemas to mirror the backend contracts.
- **Back-end:** FastAPI + Python 3.11 + SQLModel (see `Reasoning/Backend.md`), using SQLite for local development with a Postgres migration path.
- **AI/LM Layer:** LangChain RunnableSequence with OpenAI GPT‑4o mini as the initial provider plus a deterministic mock adapter for demos/CI (`Reasoning/Model_Integration.md`).
- **Data & Storage:** SQLite/Postgres for experiments + suggestions. Attachments (if any) are stored locally during the slice; S3-style storage is deferred to the foreseen plan.
- **Infra Tooling & Cloud:** Local pnpm/Poetry workflows. Optional lightweight Docker Compose (`web`, `api`, `db`, `ai-mock`). Cloud deployment and Terraform live in the foreseen documents.
- **Observability:** FastAPI/Next.js structured logs to stdout and basic request timing. Advanced tracing/log aggregation is part of the foreseen roadmap.

> Detailed trade-offs for each layer live in the `Reasoning/` folder; this plan summarizes the selected path and how it maps to the deliverables.

## 4. System Overview
The platform is split into three services:
1. **Client app** collects structured inputs, enforces validation, and displays AI outputs with status indicators.
2. **Application API** handles auth (future-ready), persistence, workflow orchestration, and acts as the gateway to AI.
3. **AI Recommendation Service** encapsulates prompt engineering, model selection, guardrails, and caching.

Diagram source: `docs/diagrams/architecture.md` (render via Mermaid CLI or Markdown preview).

```mermaid
graph TD
    subgraph Client
        ui[Next.js 14 UI]
    end

    subgraph API
        fastapi[FastAPI + SQLModel API]
    end

    subgraph AI
        langchain[LangChain Adapter]
        mock[Deterministic Mock]
        provider["GPT-4o mini / HF Endpoint"]
    end

    subgraph Storage
        db[(SQLite / Postgres)]
    end

    ui -->|REST/JSON| fastapi
    fastapi -->|Persist Experiment| db
    fastapi -->|Request Suggestion| langchain
    langchain -->|Call Model| provider
    langchain -->|Dry Run| mock
    langchain -->|Return Suggestion| fastapi
    fastapi -->|Response w/ provenance| ui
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
- Background work handled via FastAPI `BackgroundTasks`; Celery/worker pools are deferred to the foreseen plan.
- Response envelopes include metadata (timestamp, model version, intern ownership for auditing).

### 5.3 Data Layer
- SQLModel models: `Experiment`, `Suggestion`, `AuditLog`.
- Migrations handled via Alembic (or SQLModel-based migrations) starting Sprint 2.
- Repository pattern isolates DB logic, enabling an in-memory adapter for unit tests.

### 5.4 AI/LM Service
- LangChain template → model call → output parser. No retriever or RAG in the initial slice.
- Guardrails: clamp numeric ranges, enforce units, and fall back to the deterministic mock when validation fails.
- Caching: omitted for the vertical slice (described in the foreseen plan).
- Logging: basic prompt/response summaries stored alongside the suggestion record.

### 5.5 Observability & Security
- Console/JSON logs emitted by FastAPI + Uvicorn with a simple request ID per response.
- Auth is stubbed via a shared bearer token so we can focus on functionality (real auth deferred).
- Secrets live in `.env` for now; managed secret stores are part of the foreseen rollout.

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
- **Phase 1 (Current plan):** LangChain RunnableSequence + OpenAI GPT-4o mini, prompt templates tuned with domain heuristics, deterministic mock adapter for CI/demos. No caching layer required.
- **Phase 2:** Swap provider to Hugging Face inference endpoint or self-hosted instruct model, optionally layer retrieval from historical experiments (LlamaIndex/FAISS) to ground outputs.
- **Guardrails:** numeric range clamps, unit normalization, safety filters, “reject when unsure” fallback prompt, plus schema validation via Pydantic before persisting.
- **Evaluation:** benchmark payload suite with expected ranges, latency/error dashboards, nightly smoke tests that run against both mock and real providers to catch drift.

## 9. Infrastructure & DevOps
- **Local baseline:** Run `pnpm dev` (web) and `poetry run uvicorn` (api) side-by-side. A lightweight Docker Compose file may orchestrate `api`, `db`, and `ai-mock` later, but Redis/MinIO/etc. are not required for the slice.
- **CI/CD:** GitHub Actions runs lint (ESLint, Ruff) and tests (Vitest, Pytest). Container builds and preview deploys are future enhancements.
- **Cloud target:** Documented separately in the foreseen plan (AWS-first). For the vertical slice we stay local/mocked per the project brief.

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
1. Render `docs/diagrams/architecture.md` to PNG/SVG for reuse in README, slides, and D4 video.
2. Scaffold `web/` (Next.js 14 + TypeScript) and `api/` (FastAPI + SQLModel) with a shared schema package generated from OpenAPI → Zod.
3. (Optional) Add a minimal Docker Compose stack (`api`, `db`, `ai-mock`) and smoke tests in CI.
4. Implement LangChain adapter with both OpenAI GPT-4o mini and the deterministic mock; wire guardrails + caching.
5. Capture future cloud/IaC work inside the `Foreseen/` documents (e.g., Terraform for AWS) so it doesn’t block the slice.

## 13. Supporting References
- `Reasoning/FrontEnd.md` — expanded comparison of React, Next.js, Remix, SvelteKit, and why we selected React + Next.js 14 + TypeScript.
- `Reasoning/Backend.md` — evaluation of FastAPI, Django/DRF, Node stacks, and the rationale for FastAPI + Python 3.11 + SQLModel.
- `Reasoning/Model_Integration.md` — trade-offs between LangChain, Hugging Face, OpenAI SDK, mock adapters, and our chosen integration plan.
- `Reasoning/Cloud.md` — cloud deployment considerations, why we prototype locally with Docker Compose, and how we target AWS (with alternates).