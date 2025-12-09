# (cmd + shift + V) to view
# Back-end Stack Reasoning

This note expands on the "Python (FastAPI or Django) or Node.js" constraint from `AI-SaaS-Prototype_Project_Brief.md` and compares realistic options for the Company vertical slice.

## Quick Comparison

| Option | Why consider it | Trade-offs |
| --- | --- | --- |
| **FastAPI + Python 3.11** | Async-first, Pydantic models, automatic OpenAPI docs, easy LangChain integration, great DX | Requires assembling auth/admin pieces, fewer batteries than Django |
| **Django + Django REST Framework** | Mature ORM, admin UI, strong auth story, large community | Heavier stack, less async-friendly, more ceremony for lightweight APIs |
| **Node.js + Express** | Minimal, flexible, massive ecosystem, good if team prefers JS everywhere | Manual structure, no typing unless you add TypeScript, harder to enforce consistency |
| **Node.js + NestJS (TypeScript)** | Opinionated modules, decorators, DI similar to Angular/.NET, first-class testing | Steeper learning curve if team isn’t familiar with Nest/TS patterns |
| **Python + Sanic/FastAPI hybrid** | Ultra-fast async microservices, fine-grained control | Less community support, more wiring compared to FastAPI |

## Mermaid Overview

```mermaid
mindmap
  root((Back-end Options))
    FastAPI + Python 3.11
      Pros :: Async, Pydantic, OpenAPI, LangChain-friendly
      Cons :: Minimal batteries, must add admin/auth
    Django + DRF
      Pros :: ORM, admin, auth, mature ecosystem
      Cons :: Heavier, less async, more ceremony
    Node + Express
      Pros :: Lightweight, huge npm ecosystem
      Cons :: Structure + typing up to you
    Node + NestJS
      Pros :: Opinionated modules, TypeScript, DI, testing
      Cons :: Learning curve, more boilerplate
    Python + Sanic
      Pros :: Very fast async microservices
      Cons :: Smaller community, more wiring
```

> Tip: Use Cursor’s Markdown preview (`Cmd+Shift+V`) to render the Mermaid diagram inline.

## Recommendation Snapshot

- **Primary selection: FastAPI + Python 3.11 + SQLModel**
  - Already aligned with AI/ML ecosystem (Pydantic, LangChain, Hugging Face SDKs).
  - Type-hinted models auto-generate OpenAPI → shared TypeScript types for the front-end.
  - Async execution plus BackgroundTasks let us defer AI calls without blocking requests.
- **Alternative if “full batteries” (admin/auth/UI) needed:** Django + DRF ships an admin panel, ORM, and auth out of the box, so it’s ideal when internal tooling velocity trumps lean services.
- **Alternative if we want JS-only stack:** Node.js + NestJS (TypeScript) to share models with a TypeScript front-end, at the cost of leaving Python AI libraries.

