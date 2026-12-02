from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from deepresearch.config import load_config
from deepresearch.doctor import check_playwright_import, check_browser_binary, run_doctor


def test_playwright_import_check():
    r = check_playwright_import()
    assert r["ok"] is True
    assert r["name"] == "playwright"


def test_browser_binary_check():
    r = check_browser_binary()
    assert isinstance(r, dict)
    assert r["name"] == "chromium-binary"
    assert "ok" in r and "detail" in r


@pytest.mark.asyncio
async def test_run_doctor_with_mocked_browser():
    class FakeSession:
        def __init__(self, config):
            self.config = config
            self.page = MagicMock()
            self.page.goto = AsyncMock()
            self._blocked = False

        async def __aenter__(self):
            return self

        async def __aexit__(self, *exc):
            return None

        async def is_blocked(self):
            return self._blocked

    with patch("deepresearch.browser.BrowserSession", FakeSession):
        checks = await run_doctor(load_config())
    assert isinstance(checks, list)
    assert any(c["name"] == "google-reachable" and c["ok"] is True for c in checks)


@pytest.mark.asyncio
async def test_run_doctor_blocked():
    class FakeSession:
        def __init__(self, config):
            self.config = config
            self.page = MagicMock()
            self.page.goto = AsyncMock()

        async def __aenter__(self):
            return self

        async def __aexit__(self, *exc):
            return None

        async def is_blocked(self):
            return True

    with patch("deepresearch.browser.BrowserSession", FakeSession):
        checks = await run_doctor(load_config())
    gr = [c for c in checks if c["name"] == "google-reachable"][0]
    assert gr["ok"] is False


@pytest.mark.asyncio
async def test_run_doctor_no_sync_api_error():
    class FakeSession:
        def __init__(self, config):
            self.config = config
            self.page = MagicMock()
            self.page.goto = AsyncMock()
            self._blocked = False

        async def __aenter__(self):
            return self

        async def __aexit__(self, *exc):
            return None

        async def is_blocked(self):
            return self._blocked

    with patch("deepresearch.browser.BrowserSession", FakeSession):
        checks = await run_doctor(load_config())
    cb = [c for c in checks if c["name"] == "chromium-binary"][0]
    assert "Sync API inside the asyncio" not in cb["detail"]
    assert "Playwright Sync API inside the asyncio" not in cb["detail"]
