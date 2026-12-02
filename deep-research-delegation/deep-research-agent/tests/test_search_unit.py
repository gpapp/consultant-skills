import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from pathlib import Path
from deepresearch.search import search_once
from deepresearch.config import load_config

FIX = Path(__file__).parent / "fixtures"


class FakeSession:
    def __init__(self, html, url="https://www.google.com/search?q=q", eval_len=None):
        self.page = MagicMock()
        self.page.content = AsyncMock(return_value=html)
        self.page.url = url
        if eval_len is None:
            eval_len = len(html)
        self.page.evaluate = AsyncMock(return_value=eval_len)
        self.page.goto = AsyncMock()
        self.config = load_config(min_delay_s=0)
    async def goto_ai_mode(self, q):
        pass
    async def goto_search(self, q):
        pass
    async def is_blocked(self):
        return False
    async def accept_consent(self):
        pass


@pytest.mark.asyncio
async def test_search_once_returns_result():
    html = (FIX / "ai_overview_present.html").read_text()
    sess = FakeSession(html)
    sess.goto_ai_mode = AsyncMock()
    with patch("deepresearch.search.asyncio.sleep", new=AsyncMock()):
        res = await search_once(sess, "q")
    assert res.ai_overview.present is True
    sess.goto_ai_mode.assert_awaited()


@pytest.mark.asyncio
async def test_search_once_blocked_url():
    html = (FIX / "ai_overview_present.html").read_text()
    sess = FakeSession(html, url="https://www.google.com/sorry/index?continue=1")
    with patch("deepresearch.search.asyncio.sleep", new=AsyncMock()):
        res = await search_once(sess, "q")
    assert res.blocked is True
    assert "unusual traffic" in (res.error or "")


@pytest.mark.asyncio
async def test_search_once_blocked_html():
    html = (FIX / "blocked.html").read_text()
    sess = FakeSession(html)
    with patch("deepresearch.search.asyncio.sleep", new=AsyncMock()):
        res = await search_once(sess, "q")
    assert res.blocked is True


@pytest.mark.asyncio
async def test_search_once_spaces_requests_at_random_intervals():
    """A fixed delay is a bot signature; gaps must vary but stay >= min_delay_s."""
    html = (FIX / "ai_overview_present.html").read_text()
    sess = FakeSession(html)
    sess.config = load_config(min_delay_s=5.0)
    delays = []

    async def capture(delay):
        # Ignore the 2s stability-poll sleeps; only pacing gaps are >= min_delay_s.
        if delay >= 5.0:
            delays.append(delay)

    with patch("deepresearch.search.asyncio.sleep", new=capture):
        for _ in range(20):
            await search_once(sess, "q")

    assert len(delays) == 20
    assert all(5.0 <= d <= 10.0 for d in delays)
    assert len(set(delays)) > 1
