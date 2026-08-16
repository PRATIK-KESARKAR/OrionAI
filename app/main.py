"""FastAPI application entrypoint."""

from __future__ import annotations

from fastapi import FastAPI

from app.api.routes import router
from app.utils.logger import configure_logging


def create_app() -> FastAPI:
    """Create and configure the OrionAI FastAPI application."""

    configure_logging()
    app = FastAPI(title="OrionAI", version="0.1.0")
    app.include_router(router)
    return app


app = create_app()
