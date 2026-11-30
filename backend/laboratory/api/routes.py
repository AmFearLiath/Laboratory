"""Initial HTTP routes for the Laboratory API."""

from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Request, status

from laboratory import __version__
from laboratory.api.schemas import (
    HealthResponse,
    ModelInfo,
    ModelsResponse,
    PlaygroundChatRequest,
    PlaygroundChatResponse,
    ProviderStatusResponse,
)
from laboratory.providers.ollama import OllamaProvider, OllamaProviderError

router = APIRouter(prefix="/api")


def get_provider(request: Request) -> OllamaProvider:
    """Retrieve the process-scoped Ollama adapter from application state."""

    return request.app.state.ollama_provider


@router.get("/health", response_model=HealthResponse, tags=["system"])
async def health() -> HealthResponse:
    """Basic process health check; does not require Ollama to be running."""

    return HealthResponse(status="ok", service="laboratory", version=__version__)


@router.get(
    "/providers/ollama/status",
    response_model=ProviderStatusResponse,
    tags=["providers"],
)
async def ollama_status(
    provider: Annotated[OllamaProvider, Depends(get_provider)],
) -> ProviderStatusResponse:
    """Check whether the configured Ollama endpoint responds."""

    try:
        version_payload = await provider.version()
        return ProviderStatusResponse(
            base_url=provider.base_url,
            reachable=True,
            version=str(version_payload.get("version", "unknown")),
        )
    except OllamaProviderError as exc:
        return ProviderStatusResponse(
            base_url=provider.base_url,
            reachable=False,
            error=str(exc),
        )


@router.get(
    "/providers/ollama/models",
    response_model=ModelsResponse,
    tags=["providers"],
)
async def ollama_models(
    provider: Annotated[OllamaProvider, Depends(get_provider)],
) -> ModelsResponse:
    """List locally installed Ollama models."""

    try:
        raw_models = await provider.list_models()
        models = [ModelInfo.model_validate(item) for item in raw_models]
        return ModelsResponse(models=models)
    except OllamaProviderError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc


@router.post(
    "/playground/chat",
    response_model=PlaygroundChatResponse,
    tags=["playground"],
)
async def playground_chat(
    body: PlaygroundChatRequest,
    provider: Annotated[OllamaProvider, Depends(get_provider)],
) -> PlaygroundChatResponse:
    """Send a single chat request to the selected local Ollama model."""

    messages = [message.model_dump() for message in body.messages]

    try:
        payload: dict[str, Any] = await provider.chat(
            model=body.model,
            messages=messages,
            options=body.options,
        )
    except OllamaProviderError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc

    raw_message = payload.get("message")
    if not isinstance(raw_message, dict):
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Ollama response did not contain a valid message.",
        )

    try:
        message = {
            "role": raw_message.get("role", "assistant"),
            "content": raw_message.get("content", ""),
        }
        return PlaygroundChatResponse(
            model=str(payload.get("model", body.model)),
            message=message,
            done=bool(payload.get("done", True)),
            total_duration=payload.get("total_duration"),
            load_duration=payload.get("load_duration"),
            prompt_eval_count=payload.get("prompt_eval_count"),
            prompt_eval_duration=payload.get("prompt_eval_duration"),
            eval_count=payload.get("eval_count"),
            eval_duration=payload.get("eval_duration"),
        )
    except (TypeError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Could not normalize Ollama response: {exc}",
        ) from exc
