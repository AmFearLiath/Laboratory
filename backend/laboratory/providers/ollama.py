"""Asynchronous adapter for the local Ollama HTTP API.

This module deliberately contains all Ollama-specific HTTP details. Agent,
experiment, and environment code should depend on provider-neutral contracts
instead of making HTTP requests to Ollama directly.
"""

from typing import Any

import httpx


class OllamaProviderError(RuntimeError):
    """Raised when Ollama cannot satisfy a provider request."""


class OllamaProvider:
    """Small, provider-focused client for Ollama's local HTTP API."""

    provider_id = "ollama"
    display_name = "Ollama"

    def __init__(
        self,
        base_url: str,
        timeout_seconds: float = 120.0,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self._owns_client = client is None
        self._client = client or httpx.AsyncClient(
            base_url=self.base_url,
            timeout=httpx.Timeout(timeout_seconds),
        )

    async def close(self) -> None:
        """Close the HTTP client when this adapter created it."""

        if self._owns_client:
            await self._client.aclose()

    async def version(self) -> dict[str, Any]:
        """Return Ollama version information."""

        return await self._request("GET", "/api/version")

    async def list_models(self) -> list[dict[str, Any]]:
        """Return locally available Ollama models."""

        payload = await self._request("GET", "/api/tags")
        models = payload.get("models", [])
        if not isinstance(models, list):
            raise OllamaProviderError("Ollama returned an invalid model list.")
        return models

    async def show_model(self, model: str) -> dict[str, Any]:
        """Return metadata and template information for one installed model."""

        return await self._request("POST", "/api/show", json={"model": model})

    async def chat(
        self,
        model: str,
        messages: list[dict[str, str]],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Execute one non-streaming chat request.

        Streaming is intentionally omitted from the first vertical slice. It
        will be added through a separate streaming interface so the API can
        expose progress without changing the provider-neutral domain model.
        """

        payload: dict[str, Any] = {
            "model": model,
            "messages": messages,
            "stream": False,
        }
        if options:
            payload["options"] = options

        return await self._request("POST", "/api/chat", json=payload)

    async def _request(
        self,
        method: str,
        path: str,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Send a request and normalize transport/API errors."""

        try:
            response = await self._client.request(method, path, **kwargs)
            response.raise_for_status()
            payload = response.json()
        except httpx.TimeoutException as exc:
            raise OllamaProviderError("Ollama request timed out.") from exc
        except httpx.ConnectError as exc:
            raise OllamaProviderError(
                f"Could not connect to Ollama at {self.base_url}."
            ) from exc
        except httpx.HTTPStatusError as exc:
            detail = exc.response.text[:500]
            raise OllamaProviderError(
                f"Ollama returned HTTP {exc.response.status_code}: {detail}"
            ) from exc
        except (httpx.RequestError, ValueError) as exc:
            raise OllamaProviderError(f"Ollama request failed: {exc}") from exc

        if not isinstance(payload, dict):
            raise OllamaProviderError("Ollama returned an unexpected response.")
        return payload
