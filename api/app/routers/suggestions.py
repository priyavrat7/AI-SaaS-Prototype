# pyright: reportMissingImports=false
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
    # ensure experiment exists (reuse payload or fetch real record)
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