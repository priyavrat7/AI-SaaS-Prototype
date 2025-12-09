# API (FastAPI + SQLModel)

This directory hosts the simplified vertical-slice backend described in D1. The initial scope keeps only the pieces required to serve the end-to-end demo:

1. Receive experiment payloads.
2. Persist experiments and suggestions.
3. Call the LangChain adapter (real or deterministic mock).
4. Return the structured response to the Next.js client.

## Structure

```
api/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI entrypoint, router mounting
│   ├── deps.py              # DB session + AI client dependencies
│   ├── schemas.py           # Pydantic/SQLModel models
│   ├── services/
│   │   └── ai.py            # LangChain + mock adapter shim
│   └── routers/
│       ├── __init__.py
│       └── health.py        # Basic readiness endpoint (extends later)
├── pyproject.toml           # Poetry config
└── .env.example             # Local configuration
```

## Run locally

```bash
cd api
poetry install
poetry run uvicorn app.main:app --reload --port 8000
```

Once Docker Compose is in place, the service will be launched via `docker compose up api`.

