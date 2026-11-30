"""FastAPI application factory and process lifecycle."""
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from laboratory import __version__
from laboratory.api.lab_routes import router as laboratory_router
from laboratory.api.routes import router
from laboratory.providers.ollama import OllamaProvider
from laboratory.providers.registry import ProviderRegistry
from laboratory.settings import get_settings
from laboratory.storage import initialize_database


def create_app() -> FastAPI:
    """Create the local Laboratory API and serve its browser dashboard."""
    settings = get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        initialize_database()

        # Only trusted adapters are registered here. Agents never receive
        # this registry and cannot register or execute arbitrary providers.
        registry = ProviderRegistry()
        ollama = OllamaProvider(
            base_url=settings.ollama_base_url,
            timeout_seconds=settings.ollama_timeout_seconds,
        )
        registry.register(ollama)
        app.state.provider_registry = registry

        # Temporary compatibility alias for code not yet migrated to the
        # provider-neutral registry.
        app.state.ollama_provider = ollama
        try:
            yield
        finally:
            await registry.close()

    application = FastAPI(
        title=settings.app_name,
        description="Local-first AI agent experimentation API.",
        version=__version__,
        lifespan=lifespan,
    )
    application.include_router(router)
    application.include_router(laboratory_router)

    frontend = Path(__file__).resolve().parents[2] / "frontend"
    if frontend.is_dir():
        application.mount("/static", StaticFiles(directory=frontend), name="static")

        @application.get("/", include_in_schema=False)
        async def dashboard():
            from fastapi.responses import FileResponse
            return FileResponse(frontend / "index.html")

    return application


app = create_app()
