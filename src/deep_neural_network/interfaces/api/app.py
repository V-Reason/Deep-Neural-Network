"""FastAPI application factory assembling CORS, AppContainer, and `/api/v1` routes."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from deep_neural_network import __version__
from deep_neural_network.interfaces.api.errors import register_exception_handlers
from deep_neural_network.interfaces.api.routes import api_v1_router
from deep_neural_network.interfaces.api.samples import SampleFaceCatalog
from deep_neural_network.interfaces.api.settings import ApiSettings
from deep_neural_network.interfaces.container import AppContainer, build_container


def create_app(
    *,
    settings: ApiSettings | None = None,
    container: AppContainer | None = None,
) -> FastAPI:
    """Build a configured FastAPI application instance backed by AppContainer."""
    resolved_settings = settings or ApiSettings.from_env()
    resolved_container = container or build_container(
        db_path=resolved_settings.db_path,
        artifacts_dir=resolved_settings.artifacts_dir,
        cache_dir=resolved_settings.cache_dir,
    )
    sample_catalog = SampleFaceCatalog(
        cache_dir=resolved_settings.cache_dir,
        samples_dir=resolved_settings.samples_dir,
        image_codec=resolved_container.image_codec,
    )

    app = FastAPI(
        title="Deep Neural Network Experiment & Face Recognition API",
        description=(
            "Phase 1 read-only experiment leaderboard, NumPy vs PyTorch comparison analytics, "
            "and real-time single-face Top-K inference backend (with Phase 2 extension slot)."
        ),
        version=__version__,
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        openapi_url="/api/openapi.json",
    )
    app.state.settings = resolved_settings
    app.state.container = resolved_container
    app.state.sample_catalog = sample_catalog

    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(resolved_settings.cors_origins),
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
    )
    register_exception_handlers(app)
    app.include_router(api_v1_router)
    return app


def create_default_app() -> FastAPI:
    """Zero-arg ASGI factory entrypoint for `uvicorn --factory`."""
    return create_app()
