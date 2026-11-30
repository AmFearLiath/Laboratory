"""Tests for the explicit, provider-neutral adapter registry."""

import pytest

from laboratory.providers.registry import (
    ProviderNotFoundError,
    ProviderRegistry,
)


class FakeProvider:
    provider_id = "fake"
    display_name = "Fake Provider"

    async def chat(self, model, messages, options=None):
        return {"model": model, "message": {"role": "assistant", "content": "ok"}}

    async def list_models(self):
        return [{"name": "fake-model"}]

    async def version(self):
        return {"version": "test"}

    async def close(self):
        return None


def test_registry_resolves_provider_case_insensitively():
    registry = ProviderRegistry()
    provider = FakeProvider()
    registry.register(provider)

    assert registry.get("FAKE") is provider


def test_registry_rejects_duplicate_provider_ids():
    registry = ProviderRegistry()
    registry.register(FakeProvider())

    with pytest.raises(ValueError, match="already registered"):
        registry.register(FakeProvider())


def test_registry_reports_unknown_provider():
    registry = ProviderRegistry()

    with pytest.raises(ProviderNotFoundError, match="not available"):
        registry.get("missing")


def test_registry_lists_safe_provider_descriptors():
    registry = ProviderRegistry()
    registry.register(FakeProvider())

    assert registry.list_providers() == [
        {"id": "fake", "name": "Fake Provider", "available": True}
    ]
