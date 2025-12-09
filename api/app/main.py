# pyright: reportMissingImports=false

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
# Find .env in the api/ directory (one level up from app/main.py)
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

# Import modules
from importlib import import_module
from typing import TYPE_CHECKING



if TYPE_CHECKING:
    from fastapi import FastAPI  # pragma: no cover
else:
    FastAPI = import_module("fastapi").FastAPI

CORSMiddleware = import_module("fastapi.middleware.cors").CORSMiddleware

from . import deps
from .routers import experiments, suggestions, health

deps.init_db()

app = FastAPI(title="Company Vertical Slice API")

allowed_origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:3100",
    "http://127.0.0.1:3100",
]

extra_origin = os.getenv("CORS_ORIGIN")
if extra_origin:
    allowed_origins.append(extra_origin)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(experiments.router)
app.include_router(suggestions.router)