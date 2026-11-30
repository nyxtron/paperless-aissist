"""Ollama says in the body why it turned a vision page down.

The status line alone ("500 Internal Server Error") leaves the user guessing
whether the model failed to load, ran out of memory or got a broken image (#61).
"""

import httpx
import pytest

from app.exceptions import LLMError, LLMUnavailableError
from app.services.llm_handler import LLMHandler


class StatusTransport(httpx.AsyncBaseTransport):
    def __init__(self, status: int, body: dict):
        self.status = status
        self.body = body

    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        return httpx.Response(self.status, json=self.body, request=request)


class TimeoutTransport(httpx.AsyncBaseTransport):
    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("", request=request)


def _handler(transport: httpx.AsyncBaseTransport) -> LLMHandler:
    handler = LLMHandler(provider="ollama", model="ocr", api_base="http://ollama.test")
    handler._client = httpx.AsyncClient(base_url=handler.api_base, transport=transport)
    return handler


async def _read_page(handler: LLMHandler):
    await handler.vision_complete(system_prompt="read", images=[b"page"], json_mode=False)


@pytest.mark.asyncio
async def test_a_server_error_keeps_ollamas_reason_and_is_retried(caplog):
    handler = _handler(StatusTransport(500, {"error": "model runner stopped while loading"}))

    with pytest.raises(LLMUnavailableError) as raised:
        await _read_page(handler)

    assert "model runner stopped while loading" in str(raised.value)
    assert "model runner stopped while loading" in caplog.text


@pytest.mark.asyncio
async def test_a_refused_page_keeps_ollamas_reason():
    # Body as Ollama 0.40.19 sends it for bytes that are no image.
    handler = _handler(StatusTransport(400, {"error": "Failed to load image or audio file"}))

    with pytest.raises(LLMError) as raised:
        await _read_page(handler)

    assert not isinstance(raised.value, LLMUnavailableError)
    assert "Failed to load image or audio file" in str(raised.value)


@pytest.mark.asyncio
async def test_a_timeout_still_names_itself():
    handler = _handler(TimeoutTransport())

    with pytest.raises(LLMUnavailableError) as raised:
        await _read_page(handler)

    assert "ReadTimeout" in str(raised.value)
