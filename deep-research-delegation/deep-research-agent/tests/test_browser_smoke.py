import pytest
from deepresearch.config import load_config
from deepresearch.browser import BrowserSession


@pytest.mark.network
async def test_browser_opens_google():
    cfg = load_config(headless=True)
    async with BrowserSession(cfg) as sess:
        await sess.page.goto("https://www.google.com/")
        assert "Google" in await sess.page.title()
