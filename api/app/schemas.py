# pyright: reportMissingImports=false
from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class ExperimentBase(SQLModel):
    operator: str
    component_a_ratio: float
    component_b_ratio: float
    temperature_c: float
    notes: Optional[str] = Field(default=None)


class Experiment(ExperimentBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class ExperimentCreate(ExperimentBase):
    pass


class Suggestion(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    experiment_id: int = Field(index=True, foreign_key="experiment.id")
    recommendation: str
    confidence: float
    model: str
    latency_ms: int
    created_at: datetime = Field(default_factory=datetime.utcnow)


class SuggestionCreate(SQLModel):
    experiment_id: int
    payload: dict


class SuggestionResponse(SQLModel):
    suggestion_id: int
    recommendation: str
    confidence: float
    model: str
    latency_ms: int

