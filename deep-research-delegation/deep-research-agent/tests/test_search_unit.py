import asyncio
from unittest.mock import AsyncMock, patch

import pytest

from deepresearch.config import load_config
from deepresearch.models import Citation
from deepresearch.search import search_once
from deepresearch.api_client import ApiError


@pytest.mark.asyncio
async def test_search_once_returns_result():
    cfg = load_config(api_key="key", min_delay_s=0)
    fake = AsyncMock(
        return_value={
            "answer": "ans",
            "citations": [Citation(title="T", url="https://e.com")],
            "followups": ["q2"],
            "raw": {},
            "grounded": True,
        }
    )
    with patch("deepresearch.search.query_gemini", fake):
        with patch("deepresearch.search.asyncio.sleep", new=AsyncMock()):
            res = await search_once(cfg, "q")
    assert res.ai_overview.text_markdown == "ans"
    assert [c.url for c in res.ai_overview.citations] == ["https://e.com"]
    assert res.related_searches == ["q2"]


@pytest.mark.asyncio
async def test_search_once_api_error():
    cfg = load_config(api_key="key", min_delay_s=0)
    fake = AsyncMock(side_effect=ApiError("boom", "network_error"))
    with patch("deepresearch.search.query_gemini", fake):
        with patch("deepresearch.search.asyncio.sleep", new=AsyncMock()):
            res = await search_once(cfg, "q")
    assert res.blocked is False
    assert res.error == "boom"


@pytest.mark.asyncio
async def test_search_once_no_grounded_sets_error():
    cfg = load_config(api_key="key", min_delay_s=0)
    fake = AsyncMock(
        return_value={
            "answer": "ans",
            "citations": [],
            "followups": [],
            "raw": {},
            "grounded": False,
        }
    )
    with patch("deepresearch.search.query_gemini", fake):
        with patch("deepresearch.search.asyncio.sleep", new=AsyncMock()):
            res = await search_once(cfg, "q")
    assert res.error


@pytest.mark.asyncio
async def test_search_once_empty_answer_sets_error():
    cfg = load_config(api_key="key", min_delay_s=0)
    fake = AsyncMock(
        return_value={
            "answer": "",
            "citations": [],
            "followups": [],
            "raw": {},
            "grounded": True,
        }
    )
    with patch("deepresearch.search.query_gemini", fake):
        with patch("deepresearch.search.asyncio.sleep", new=AsyncMock()):
            res = await search_once(cfg, "q")
    assert res.error


@pytest.mark.asyncio
async def test_search_once_random_delay():
    cfg = load_config(api_key="key", min_delay_s=5.0)
    fake = AsyncMock(return_value={"answer": "a", "citations": [], "followups": [], "raw": {}})
    delays = []

    async def capture(delay):
        if delay >= 5.0:
            delays.append(delay)

    with patch("deepresearch.search.query_gemini", fake):
        with patch("deepresearch.search.asyncio.sleep", new=capture):
            for _ in range(20):
                await search_once(cfg, "q")

    assert len(delays) == 20
    assert all(5.0 <= d <= 10.0 for d in delays)
    assert len(set(delays)) > 1