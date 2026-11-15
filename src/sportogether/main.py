"""App factory. Run with: uvicorn sportogether.main:create_app --factory --reload"""

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import sessionmaker

from sportogether.api.routers import health, sports, venues, watch_parties
from sportogether.config import Settings
from sportogether.db import make_engine
from sportogether.domain.errors import NotFoundError, WatchPartyFullError
from sportogether.repositories.sql import Base


def _error_handler(status_code: int):
    def handler(_: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(status_code=status_code, content={"detail": str(exc)})

    return handler


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()
    engine = make_engine(settings.database_url)
    Base.metadata.create_all(engine)  # fine for the MVP; Alembic migrations come later

    app = FastAPI(title="Sportogether", version="0.1.0")
    app.state.session_factory = sessionmaker(engine, expire_on_commit=False)

    for module in (health, sports, venues, watch_parties):
        app.include_router(module.router)

    app.add_exception_handler(NotFoundError, _error_handler(status.HTTP_404_NOT_FOUND))
    app.add_exception_handler(WatchPartyFullError, _error_handler(status.HTTP_409_CONFLICT))
    return app
