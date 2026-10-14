"""The FastAPI application: routers, the error envelope, request ids, CORS for the local web app."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from callqa_engine.rubric.loader import load_rubric
from callqa_shared.logs import configure_logging
from callqa_shared.version import app_version

from .db.connection import migrate
from .errors import install_error_handlers
from .messages import SERVICE_NAME
from .middleware import RequestContextMiddleware
from .routes import calls, insights, review
from .settings import Settings, load_settings

TITLE = "Call Quality AI"


def create_app(settings: Settings | None = None) -> FastAPI:
    config = settings or load_settings()
    configure_logging(SERVICE_NAME, config.env, config.log_level)
    migrate(config.db_path)
    app = FastAPI(title=TITLE, version=app_version())
    app.state.settings = config
    app.state.rubric = load_rubric(config.rubric_path)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(config.cors_origins),
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type", "X-Reviewer", "X-Request-ID", "Range"],
        expose_headers=["X-Request-ID", "Content-Range", "Accept-Ranges"],
    )
    app.add_middleware(RequestContextMiddleware)
    install_error_handlers(app)
    app.include_router(insights.router)
    app.include_router(calls.router)
    app.include_router(review.router)
    return app
