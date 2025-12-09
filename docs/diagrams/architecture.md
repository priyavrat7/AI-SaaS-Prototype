```mermaid
graph TD
    %% Minimal vertical-slice flow: Client ↔ API ↔ AI ↔ Storage.
    subgraph Client
        ui[Next.js 16 UI]
    end

    subgraph API
        fastapi[FastAPI + SQLModel API]
    end

    subgraph AI
        langchain[LangChain Adapter]
        mock[Deterministic Mock]
        provider["OpenAI / Groq Providers"]
    end

    subgraph Storage
        db[(SQLite / PostgreSQL)]
    end

    ui -->|REST/JSON| fastapi
    fastapi -->|Persist Experiment| db
    fastapi -->|Request Suggestion| langchain
    langchain -->|Call Model| provider
    langchain -->|Dry Run| mock
    langchain -->|Return Suggestion| fastapi
    fastapi -->|Response w/ provenance| ui
```
