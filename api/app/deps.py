"""Shared FastAPI dependencies."""

# pyright: reportMissingImports=false

from collections.abc import Generator

from sqlmodel import Session, SQLModel, create_engine

from .services.ai import AIClient, get_ai_client


def _get_engine():
    # For the simplified plan we default to SQLite; environment variable wiring comes later.
    return create_engine("sqlite:///./dev.db", connect_args={"check_same_thread": False})


engine = _get_engine()


def init_db() -> None:
    SQLModel.metadata.create_all(engine, checkfirst=True)


def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session


def get_ai() -> AIClient:
    return get_ai_client()

