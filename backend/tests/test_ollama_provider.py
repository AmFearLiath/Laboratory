"""Unit tests for the Ollama provider adapter."""

import httpx
import pytest

from laboratory.providers.ollama import OllamaProvider, OllamaProviderError


@pytest.mark.asyncio
async def test_list_models_normalizes_ollama_tags_endpoint() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "GET"
        assert request.url.path == "/api/tags"
        return httpx.Response(
            200,
            json={"models": [{"name": "example:latest", "size": 123}]},
        )

    client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        base_url="http://ollama.test",
    )
    provider = OllamaProvider("http://ollama.test", client=client)

    models = await provider.list_models()

    assert models == [{"name": "example:latest", "size": 123}]
    await client.aclose()


@pytest.mark.asyncio
async def test_chat_sends_non_streaming_request_and_options() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/chat"
        payload = __import__("json").loads(request.content)
        assert payload["model"] == "example:latest"
        assert payload["stream"] is False
        assert payload["options"] == {"temperature": 0.2}
        return httpx.Response(
            200,
            json={
                "model": "example:latest",
                "message": {"role": "assistant", "content": "Hello"},
                "done": True,
            },
        )

    client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        base_url="http://ollama.test",
    )
    provider = OllamaProvider("http://ollama.test", client=client)

    result = await provider.chat(
        model="example:latest",
        messages=[{"role": "user", "content": "Hello"}],
        options={"temperature": 0.2},
    )

    assert result["message"]["content"] == "Hello"
    await client.aclose()


@pytest.mark.asyncio
async def test_connection_error_is_normalized() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("connection refused", request=request)

    client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        base_url="http://ollama.test",
    )
    provider = OllamaProvider("http://ollama.test", client=client)

    with pytest.raises(OllamaProviderError, match="Could not connect"):
        await provider.version()

    await client.aclose()
