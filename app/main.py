from __future__ import annotations

from fastapi import FastAPI

from app.api.sessions import router as sessions_router


def create_app() -> FastAPI:
    app = FastAPI(title="CDF-Agent API", version="0.1.0-stage-a")
    app.include_router(sessions_router, prefix="/api/v1")
    return app


app = create_app()

