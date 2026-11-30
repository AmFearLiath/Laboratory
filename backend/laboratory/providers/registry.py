"""Explicit registry for trusted, built-in model provider adapters.

The registry is an application service, not an agent capability. Simulated
agents never receive the registry or direct provider access.
"""

from typing import Any

from laboratory.providers.base import ModelProvider


class ProviderNotFoundError(LookupError):
    """Raised when a requested provider is not registered."""


class ProviderRegistry:
    """Resolve provider IDs to adapters registered by application startup."""

    def __init__(self) -> None:
        self._providers: dict[str, ModelProvider] = {}

    def register(self, provider: ModelProvider) -> None:
        """Register one trusted adapter, rejecting duplicate identifiers."""

        provider_id = provider.provider_id.strip().lower()
        if not provider_id:
            raise ValueError("Provider ID must not be empty.")
        if provider_id in self._providers:
            raise ValueError(f"Provider '{provider_id}' is already registered.")
        self._providers[provider_id] = provider

    def get(self, provider_id: str) -> ModelProvider:
        """Resolve a provider by its stable identifier."""

        normalized_id = provider_id.strip().lower()
        try:
            return self._providers[normalized_id]
        except KeyError as exc:
            raise ProviderNotFoundError(
                f"Provider '{normalized_id}' is not available."
            ) from exc

    def list_providers(self) -> list[dict[str, Any]]:
        """Return safe provider descriptors for the UI and API."""

        return [
            {
                "id": provider.provider_id,
                "name": provider.display_name,
                "available": True,
            }
            for provider in self._providers.values()
        ]

    async def close(self) -> None:
        """Close all registered adapters, even if one adapter fails."""

        errors: list[Exception] = []
        for provider in self._providers.values():
            try:
                await provider.close()
            except Exception as exc:  # noqa: BLE001 - close remaining adapters
                errors.append(exc)
        if errors:
            raise RuntimeError(
                f"{len(errors)} provider adapter(s) failed to close."
            ) from errors[0]
