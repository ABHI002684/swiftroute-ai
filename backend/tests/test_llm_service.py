
import asyncio

import httpx

from app.core.config import settings
from app.services.ai_assistant.llm_service import LLMService


def create_service(monkeypatch, keys="key-1,key-2"):
    monkeypatch.setattr(settings, "LLM_PROVIDER", "groq")
    monkeypatch.setattr(settings, "GROQ_API_KEYS", keys)
    monkeypatch.setattr(settings, "GROQ_API_KEY", "fallback-key")

    return LLMService()


def test_api_keys_are_loaded_and_deduplicated(monkeypatch):
    service = create_service(
        monkeypatch,
        "key-1,key-2,key-1",
    )

    assert service.api_keys == ["key-1", "key-2"]


def test_api_keys_rotate_round_robin(monkeypatch):
    service = create_service(monkeypatch)

    async def run():
        first, _ = await service._get_api_key()
        second, _ = await service._get_api_key()
        third, _ = await service._get_api_key()

        assert first == "key-1"
        assert second == "key-2"
        assert third == "key-1"

    asyncio.run(run())


def test_rate_limited_key_is_skipped(monkeypatch):
    service = create_service(monkeypatch)

    async def run():
        await service._mark_key_rate_limited("key-1", 60)

        key, wait_time = await service._get_api_key()

        assert key == "key-2"
        assert wait_time == 0

    asyncio.run(run())


def test_single_key_fallback(monkeypatch):
    service = create_service(monkeypatch, "")

    assert service.api_keys == ["fallback-key"]


def test_post_retries_with_next_key(monkeypatch):
    service = create_service(monkeypatch)

    requests = []
    responses = [
        httpx.Response(
            429,
            json={
                "error": {
                    "message": "Rate limit reached. Try again in 60s."
                }
            },
            request=httpx.Request("POST", "https://test.local"),
        ),
        httpx.Response(
            200,
            json={"result": "success"},
            request=httpx.Request("POST", "https://test.local"),
        ),
    ]

    class MockAsyncClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            pass

        async def post(self, url, headers, json):
            requests.append(headers["Authorization"])
            return responses.pop(0)

    async def no_sleep(delay):
        pass

    monkeypatch.setattr(
        "app.services.ai_assistant.llm_service.httpx.AsyncClient",
        MockAsyncClient,
    )
    monkeypatch.setattr(
        "app.services.ai_assistant.llm_service.asyncio.sleep",
        no_sleep,
    )

    async def run():
        result = await service._post(
            "https://test.local",
            {"model": "test-model"},
        )

        assert result == {"result": "success"}
        assert requests == [
            "Bearer key-1",
            "Bearer key-2",
        ]

    asyncio.run(run())
