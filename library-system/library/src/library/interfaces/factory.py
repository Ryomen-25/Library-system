from fastapi import FastAPI

from ..core.config import Settings
from ..core.container import Container
from ..core.logging import setup_logging
from . import errors
from .routes import ask, documents, health


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()
    setup_logging(settings.log_level)
    app = FastAPI(title="Library Management System")
    app.state.c = Container(settings)
    errors.register(app)
    for module in (ask, documents, health):
        app.include_router(module.router)
    return app
