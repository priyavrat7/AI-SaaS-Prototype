# AI Mock Service

Purpose: provide deterministic, offline-safe responses that mimic the LangChain/OpenAI contract so demos and CI never rely on external APIs.

MVP checklist:

- Simple FastAPI or Flask endpoint returning canned suggestion JSON.
- `prompt_hash` derived from payload to keep runs reproducible.
- Dockerfile so the service can run via `docker compose up ai-mock`.

Later, we can expand this to run pytest contract tests and support edge-case simulations.

