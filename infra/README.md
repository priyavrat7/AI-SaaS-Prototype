# Infra Plan (Simplified)

Short term: rely on Docker Compose to orchestrate all services locally.

```
services:
  web: Next.js dev server
  api: FastAPI app
  db: Postgres (or SQLite volume)
  ai-mock: deterministic AI adapter
  minio: S3-compatible storage (optional)
```

Future: migrate Compose definitions into Terraform modules targeting AWS (ECS, RDS, S3). See `docs/diagrams/architecture_foreseen.md` for the expanded view.

