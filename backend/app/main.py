"""Application FastAPI PneumoVision AI — monolithe modulaire synchrone (A02-01/02).

Lancement local (depuis la racine du depot) :
    python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --workers 1
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import Callable

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.routes import router
from .core.config import Settings, load_settings
from .core.errors import RequestContextMiddleware, install_error_handlers
from .services.model_registry import Registry, build_registry

DEV_MOCK_HEADER = "X-PneumoVision-Dev-Mock"


def create_app(settings: Settings | None = None,
               registry_factory: Callable[[Settings], Registry] | None = None) -> FastAPI:
    """Construire l'application ; ``registry_factory`` sert aux tests (registre isole)."""
    settings = settings or load_settings()
    logging.basicConfig(level=settings.log_level,
                        format="%(asctime)s %(levelname)s %(name)s %(message)s")
    factory = registry_factory or build_registry

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        # Chargement UNE fois par processus ; etat non pret si absence connue.
        app.state.registry = factory(settings)
        try:
            yield
        finally:
            app.state.registry.close()

    app = FastAPI(
        title="PneumoVision AI",
        version="1.2",
        description=("API de recherche non clinique — six operations du contrat API V1.2. "
                     "Aucun diagnostic medical."),
        lifespan=lifespan,
        docs_url="/docs" if settings.docs_enabled else None,
        redoc_url=None,
        openapi_url="/openapi.json" if settings.docs_enabled else None,
    )
    app.state.settings = settings
    mode_headers = {DEV_MOCK_HEADER: "true"} if settings.dev_mock else None
    app.state.mode_headers = mode_headers
    install_error_handlers(app)
    app.include_router(router)
    if settings.cors_allow_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=list(settings.cors_allow_origins),
            allow_methods=["GET", "POST"],
            allow_headers=["Accept", "Content-Type"],
            expose_headers=["X-Request-ID", DEV_MOCK_HEADER],
            allow_credentials=False,
        )
    app.add_middleware(RequestContextMiddleware, extra_headers=mode_headers)
    return app


app = create_app()
