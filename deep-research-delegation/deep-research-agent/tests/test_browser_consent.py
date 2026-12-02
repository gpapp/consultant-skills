import pytest

from deepresearch.browser import BrowserSession
from deepresearch.config import load_config


@pytest.mark.asyncio
async def test_accept_consent_raises_when_wall_remains():
    class FakePage:
        async def click(self, sel, timeout=3000):
            pass

        async def content(self):
            return "Before you continue to Google Search"

    sess = BrowserSession.__new__(BrowserSession)
    sess._page = FakePage()
    sess.config = load_config()

    with pytest.raises(RuntimeError):
        await sess.accept_consent()


@pytest.mark.asyncio
async def test_accept_consent_ok_when_wall_gone():
    class FakePage:
        async def click(self, sel, timeout=3000):
            raise RuntimeError("no button")

        async def content(self):
            return "<html>ok</html>"

    sess = BrowserSession.__new__(BrowserSession)
    sess._page = FakePage()
    sess.config = load_config()

    await sess.accept_consent()
