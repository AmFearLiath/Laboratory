"""Validated request and response schemas for the initial API."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class HealthResponse(BaseModel):
    status: Literal["ok"]
    service: str
    version: str


class ProviderStatusResponse(BaseModel):
    provider: Literal["ollama"] = "ollama"
    base_url: str
    reachable: bool
    version: str | None = None
    error: str | None = None


class ModelInfo(BaseModel):
    """Normalized subset of the fields returned by Ollama /api/tags."""

    model_config = ConfigDict(extra="allow")

    name: str
    model: str | None = None
    modified_at: str | None = None
    size: int | None = None
    digest: str | None = None
    details: dict[str, Any] | None = None


class ModelsResponse(BaseModel):
    provider: Literal["ollama"] = "ollama"
    models: list[ModelInfo]


class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str = Field(min_length=1)


class PlaygroundChatRequest(BaseModel):
    model: str = Field(min_length=1, max_length=200)
    messages: list[ChatMessage] = Field(min_length=1)
    options: dict[str, Any] | None = None


class PlaygroundChatResponse(BaseModel):
    model: str
    message: ChatMessage
    done: bool
    total_duration: int | None = None
    load_duration: int | None = None
    prompt_eval_count: int | None = None
    prompt_eval_duration: int | None = None
    eval_count: int | None = None
    eval_duration: int | None = None
