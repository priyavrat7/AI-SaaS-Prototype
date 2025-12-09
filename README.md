# AI-SaaS-Prototype

This repo tracks all artifacts for my AI-SaaS-Prototype initiative. It hosts the architecture plan (D1), the vertical slice implementation (D2), the developer README & onboarding notes (D3), and the product vision walk-through (D4).

## Deliverable Snapshot

| Deliverable | Description | Status |
| --- | --- | --- |
| D1 | Architecture & implementation plan in `D1_Architecture_and_Implementation_Idea.md` | ✅ drafted |
| D2 | Vertical slice web application (Next.js UI + FastAPI API + LangChain mock) | 🚧 UI & API wired locally |
| D3 | This README + intern onboarding notes | 🔄 evolving |
| D4 | Managing team foreseen work planning  | 🔄 evolving |

The project brief is stored locally (not committed); this table mirrors the latest scope.

## Tech Stack & Architecture (TL;DR)

- **Front-end:** Next.js 16 App Router, TypeScript, Tailwind, lightweight client-side fetch hooks that hit the FastAPI endpoints and print the raw JSON.
- **Back-end:** FastAPI 0.110+, Python 3.11, SQLModel over SQLite/Postgres (SQLite for this demo), FastAPI routers per resource (health, experiments, suggestions).
- **AI Layer:** LangChain RunnableSequence with OpenAI GPT-4o mini / Groq as providers + deterministic mock adapter; auto-detection based on available API keys.
- **Infra/Tooling:** Local pnpm + Poetry workflows; optional light Docker Compose for `api`, `db`, `ai-mock`, GitHub Actions for lint/tests.
- **Diagram:** `docs/diagrams/architecture.md` (Mermaid) mirrors the core vertical slice; `Foreseen/architecture_foreseen.md` captures the future-state with optional extras.

## Repository Layout

```
├── README.md                          # D3 deliverable (this file)
├── D1_Architecture_and_Implementation_Idea.md
├── Progress_Status.md                 # Deliverable completeness tracker
├── docs/
│   └── diagrams/
│       └── architecture.md            # Core vertical-slice diagram
├── Reasoning/                         # Tech stack justifications
│   ├── FrontEnd.md
│   ├── Backend.md
│   ├── Model_Integration.md
│   ├── Cloud.md
│   └── Free_AI_API_Alternatives.md
├── ImplementationGuide/               # Step-by-step setup guides
│   ├── Frontend/ReadMe.md
│   ├── ApiTest/ReadMe.md
│   └── Groq/ReadMe.md
├── web/                               # Next.js app (App Router + Tailwind CSS)
├── api/                               # FastAPI service (SQLModel + LangChain mock)
├── ai-mock/                           # Deterministic AI adapter & tests (placeholder)
├── infra/                             # Future infra artifacts
└── Foreseen/                         # Future-state plan + diagrams
    ├── architecture_foreseen.md
    └── D1_Architecture_and_Implementation_Idea_Foreseen.md
```

## Local Development Setup

1. **Prerequisites**
   - Python 3.11 + Poetry 1.8 (`curl -sSL https://install.python-poetry.org | python3 -`)
   - Node.js 20 + pnpm via Corepack  
     ```bash
     brew install node@20
     # macOS Homebrew paths (adjust for your system):
     # Apple Silicon: /opt/homebrew/opt/node@20/bin
     # Intel Mac: /usr/local/opt/node@20/bin
     export PATH="/opt/homebrew/opt/node@20/bin:$PATH"
     corepack enable
     ```
   - (Optional) Docker Desktop if you want to run db/AI mocks via Compose later

2. **Clone & install**
   ```bash
   git clone <repo> ai-saas-prototype
   cd ai-saas-prototype

   poetry install --directory api
   cd web && pnpm install && cd ..
   ```

3. **Environment variables**
   - `api/.env`: copy from `api/env.example` and configure:
     - `AI_PROVIDER`: `mock`, `openai`, `groq`, or `auto` (auto-detects from API keys)
     - `AI_MODEL`: model identifier (e.g., `gpt-4o-mini`, `llama-3.1-8b-instant`)
     - `AI_API_KEY`, `GROQ_API_KEY`, or `HUGGINGFACE_API_KEY`: depending on provider
   - `web/.env.local`: `NEXT_PUBLIC_API_BASE_URL=http://localhost:8000`.

4. **Start the stack**
   ```bash
   # API
   cd api
   poetry run uvicorn app.main:app --reload --port 8000

   # Web (new terminal)
   cd web
   pnpm dev --port 3000
   ```

5. **Run the vertical slice**
   - Navigate to `http://localhost:3000`.
   - Fill the experiment form and submit.
   - The UI first calls `POST /experiments`, then automatically calls `POST /experiments/{id}/suggestions` and prints both JSON responses in the side panel.
   - Inspect FastAPI docs at `http://localhost:8000/docs` any time.

## Testing, Linting & Quality Gates

- Front-end: `cd web && pnpm lint`
- Back-end: `cd api && poetry run ruff check && poetry run pytest` (tests arrive as we extend the slice)
- (Future) Compose smoke tests once infra scaffolding lands.

## Intern Onboarding & Mentorship Notes

- **Day 0–2 ramp-up**
  - Share D1 (`D1_Architecture_and_Implementation_Idea.md`) and this README.
  - Provide access to Linear/Jira board with bite-sized tickets (<2 days).
  - Pair on first PR; require structured PR templates (What/Why/Tests).

- **Modules & starter tasks**
  - *Intern A (Front-end)*: extend the experiment form with validation + history view, add component stories, and write Vitest smoke tests.
  - *Intern B (Back-end)*: harden `/experiments` + `/suggestions` with GET/list endpoints, add SQLModel migrations, expand Pytest coverage.
  - Shared task: deterministic AI mock + contract tests to unblock demos.

- **Feedback loop**
  - Daily async standups (Slack thread) + weekly paired walkthrough.
  - Code reviews within 24h, at least one blocking and one non-blocking comment.
  - Thursday demo/retro covers scientist feedback, observability insights, and backlog grooming for next sprint.

## Submission Checklist

- [ ] D1 updated with latest architectural decisions and roadmap.
- [ ] D2 vertical slice runs locally with `pnpm dev` + `uvicorn`.
- [ ] README (D3) stays in sync with code, includes intern onboarding guidance.
- [ ] D4 video recorded, named after repo, emailed to the hiring contact.


