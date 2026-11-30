"""FastAPI application factory and process lifecycle."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from laboratory import __version__
from laboratory.api.routes import router
from laboratory.providers.ollama import OllamaProvider
from laboratory.settings import get_settings


def create_app() -> FastAPI:
    """Create the Laboratory API application."""

    settings = get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        provider = OllamaProvider(
            base_url=settings.ollama_base_url,
            timeout_seconds=settings.ollama_timeout_seconds,
        )
        app.state.ollama_provider = provider
        try:
            yield
        finally:
            await provider.close()

    application = FastAPI(
        title=settings.app_name,
        description="Local-first AI agent experimentation API.",
        version=__version__,
        lifespan=lifespan,
    )
    application.include_router(router)
    return application


app = create_app()
