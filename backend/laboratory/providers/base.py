"""Provider-neutral contracts shared by all model adapters.

Adapters implement this interface. Agent and experiment code must not depend
on vendor-specific HTTP payloads or SDK classes.
"""

from collections.abc import Mapping
from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class ModelProvider(Protocol):
    """Minimal asynchronous contract required by Laboratory's agent runtime."""

    provider_id: str
    display_name: str

    async def chat(
        self,
        model: str,
        messages: list[dict[str, str]],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Generate one assistant response and return a normalized payload."""

    async def list_models(self) -> list[dict[str, Any]]:
        """List models currently available through this provider."""

    async def version(self) -> dict[str, Any]:
        """Return provider/runtime version information."""

    async def close(self) -> None:
        """Release resources owned by this adapter."""


def normalize_model_info(
    provider_id: str,
    model: Mapping[str, Any],
) -> dict[str, Any]:
    """Attach provider identity to model metadata without discarding fields."""

    normalized = dict(model)
    normalized["provider"] = provider_id
    return normalized
