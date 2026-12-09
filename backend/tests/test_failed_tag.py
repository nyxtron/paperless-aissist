"""A document that fails on its own account leaves the queue (#62).

With its trigger tags left on, the scheduler picked the same document up every
run and filed the same failure each time: a JPEG without text did so every five
minutes for days. A provider that is down or refusing still leaves the tags
alone, because that is no fault of the document.
"""

import json
from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest

from app.exceptions import LLMError
from app.services.control_tags import assignable_tags
from app.services.paperless import PaperlessClient
from app.services.processor import DocumentProcessor
from app.services.steps.base import StepResult

TAGS = [
    {"id": 5, "name": "ai-process"},
    {"id": 6, "name": "ai-ocr"},
    {"id": 7, "name": "ai-processed"},
    {"id": 8, "name": "kaputt"},
    {"id": 9, "name": "Steuer"},
]
CONFIG = {"modular_tag_process": "ai-process", "failed_tag": "kaputt"}


def _processor(mock_paperless, step, doc_tags):
    doc = {"id": 1, "title": "Festive Menu", "content": "", "tags": doc_tags}
    mock_paperless.get_document = AsyncMock(return_value=doc)
    mock_paperless.get_tags = AsyncMock(return_value=TAGS)
    mock_paperless.get_or_create_tag = AsyncMock(return_value={"id": 8, "name": "kaputt"})
    processor = DocumentProcessor(paperless=mock_paperless)
    processor._build_steps = AsyncMock(return_value=[step])
    processor._get_config_dict = AsyncMock(return_value=dict(CONFIG))
    processor._get_config = AsyncMock(
        side_effect=lambda key, default=None: {
            "process_tag": "ai-process",
            "processed_tag": "ai-processed",
        }.get(key, default)
    )
    processor._log_processing = AsyncMock(return_value=123)
    processor._delete_log = AsyncMock()
    processor._apply_metadata_update = AsyncMock(return_value=[])
    return processor


def _step(**execute):
    step = MagicMock()
    step.name = "title"
    step.can_handle.return_value = True
    step.execute = AsyncMock(**execute)
    step.update_metadata = AsyncMock()
    return step


async def _run(processor, mock_llm):
    mock_llm.provider = "ollama"
    mock_llm.model = "m"
    with patch(
        "app.services.processor.LLMHandlerManager.get_handler",
        AsyncMock(return_value=mock_llm),
    ):
        return await processor.process_document(1)


def _tags_written(mock_paperless):
    return set(mock_paperless.update_document.await_args.kwargs["tags"])


@pytest.mark.asyncio
async def test_a_document_without_text_trades_its_trigger_tags_for_the_failed_tag(
    mock_paperless, mock_llm
):
    step = _step(return_value=StepResult(data={}, error="No content available"))
    processor = _processor(mock_paperless, step, doc_tags=[5, 6, 9])

    result = await _run(processor, mock_llm)

    assert result["success"] is False
    mock_paperless.get_or_create_tag.assert_awaited_once_with("kaputt")
    assert _tags_written(mock_paperless) == {8, 9}


@pytest.mark.asyncio
async def test_a_refusing_provider_leaves_the_tags_alone(mock_paperless, mock_llm):
    step = _step(side_effect=LLMError("401 invalid api key"))
    processor = _processor(mock_paperless, step, doc_tags=[5, 9])

    result = await _run(processor, mock_llm)

    assert result["provider_failure"] is True
    mock_paperless.get_or_create_tag.assert_not_awaited()
    mock_paperless.update_document.assert_not_awaited()


@pytest.mark.asyncio
async def test_a_failed_tag_that_cannot_be_set_leaves_the_document_queued(
    mock_paperless, mock_llm
):
    step = _step(return_value=StepResult(data={}, error="No content available"))
    processor = _processor(mock_paperless, step, doc_tags=[5, 9])
    mock_paperless.get_or_create_tag = AsyncMock(side_effect=httpx.ConnectError("down"))

    result = await _run(processor, mock_llm)

    assert result["success"] is False
    mock_paperless.update_document.assert_not_awaited()


@pytest.mark.asyncio
@pytest.mark.parametrize("configured", ["kaputt", " KAPUTT "])
async def test_a_retry_that_succeeds_takes_the_failed_tag_off(
    mock_paperless, mock_llm, configured
):
    step = _step(return_value=StepResult(data={"title": "Festive Menu"}))
    processor = _processor(mock_paperless, step, doc_tags=[5, 8, 9])
    processor._get_config_dict = AsyncMock(return_value={**CONFIG, "failed_tag": configured})

    result = await _run(processor, mock_llm)

    assert result["success"] is True
    assert _tags_written(mock_paperless) == {7, 9}


def test_the_model_is_never_offered_the_failed_tag():
    offered = {t["name"] for t in assignable_tags(TAGS, CONFIG)}
    assert "kaputt" not in offered
    assert "ai-failed" not in {t["name"] for t in assignable_tags(
        TAGS + [{"id": 10, "name": "ai-failed"}], {}
    )}


class TagServer(httpx.AsyncBaseTransport):
    def __init__(self, tags):
        self.tags = tags
        self.created: list[dict] = []

    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        if request.method == "POST":
            body = json.loads(request.content)
            self.created.append(body)
            return httpx.Response(201, json={"id": 99, **body}, request=request)
        return httpx.Response(
            200, json={"count": len(self.tags), "next": None, "results": self.tags},
            request=request,
        )


def _client(server: TagServer) -> PaperlessClient:
    client = PaperlessClient(base_url="http://paperless.test", token="t")
    client.client = httpx.AsyncClient(transport=server)
    return client


@pytest.mark.asyncio
async def test_an_existing_tag_is_reused_whatever_its_case():
    server = TagServer([{"id": 3, "name": "AI-Failed"}])

    tag = await _client(server).get_or_create_tag("ai-failed")

    assert tag["id"] == 3
    assert server.created == []


@pytest.mark.asyncio
async def test_a_missing_tag_is_created_without_auto_matching():
    server = TagServer([{"id": 3, "name": "Steuer"}])

    tag = await _client(server).get_or_create_tag("ai-failed")

    assert tag["id"] == 99
    assert server.created == [{"name": "ai-failed", "matching_algorithm": 0}]
