1. Ensure dependencies are installed
```bash
# From project root, navigate to api directory
cd api
poetry install
```
> Poetry manages the FastAPI project's virtualenv + dependencies defined in `pyproject.toml`.

2. Add experiment & suggestion routers  
These files now exist under `api/app/routers/`:

```python
# app/routers/experiments.py
# pyright: reportMissingImports=false
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from .. import deps, schemas

router = APIRouter(prefix="/experiments", tags=["experiments"])

@router.post("", response_model=schemas.Experiment)
async def create_experiment(
    payload: schemas.ExperimentCreate, session: Session = Depends(deps.get_session)
):
    experiment = schemas.Experiment.model_validate(payload)
    session.add(experiment)
    session.commit()
    session.refresh(experiment)
    return experiment

@router.get("/{experiment_id}", response_model=schemas.Experiment)
async def get_experiment(
    experiment_id: int, session: Session = Depends(deps.get_session)
):
    stmt = select(schemas.Experiment).where(schemas.Experiment.id == experiment_id)
    experiment = session.exec(stmt).first()
    if not experiment:
        raise HTTPException(status_code=404, detail="Experiment not found")
    return experiment
```

```python
# app/routers/suggestions.py
from fastapi import APIRouter, Depends
from sqlmodel import Session
from .. import deps, schemas

router = APIRouter(prefix="/experiments", tags=["suggestions"])

@router.post("/{experiment_id}/suggestions", response_model=schemas.SuggestionResponse)
async def create_suggestion(
    experiment_id: int,
    payload: schemas.ExperimentCreate,
    session: Session = Depends(deps.get_session),
    ai=Depends(deps.get_ai),
):
    suggestion = await ai.suggest(payload.model_dump())
    suggestion_row = schemas.Suggestion(
        experiment_id=experiment_id,
        recommendation=suggestion.recommendation,
        confidence=suggestion.confidence,
        model=suggestion.model,
        latency_ms=suggestion.latency_ms,
    )
    session.add(suggestion_row)
    session.commit()
    session.refresh(suggestion_row)
    return schemas.SuggestionResponse(
        suggestion_id=suggestion_row.id,
        recommendation=suggestion_row.recommendation,
        confidence=suggestion_row.confidence,
        model=suggestion_row.model,
        latency_ms=suggestion_row.latency_ms,
    )
```

3. Register routers in `app/main.py`

```python
# pyright: reportMissingImports=false
from importlib import import_module
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastapi import FastAPI  # pragma: no cover
else:
    FastAPI = import_module("fastapi").FastAPI

from . import deps
from .routers import experiments, suggestions, health

deps.init_db()
app = FastAPI(title="Company Vertical Slice API")

app.include_router(health.router)
app.include_router(experiments.router)
app.include_router(suggestions.router)
```

4. Initialize the DB  
Handled by `deps.init_db()` (called from `app/main.py`).

5. Run the API
```bash
poetry run uvicorn app.main:app --reload --port 8000
```

6. Test the flow quickly (validated via Postman)
- `POST /experiments` with JSON payload (operator, ratios, temperature, notes) → returns experiment ID (200 OK).
- `POST /experiments/{id}/suggestions` with the same payload → deterministic mock suggestion stored (200 OK).