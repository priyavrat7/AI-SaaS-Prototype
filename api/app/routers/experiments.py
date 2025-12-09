# pyright: reportMissingImports=false
# app/routers/experiments.py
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