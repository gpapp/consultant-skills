import asyncio
from playwright.async_api import async_playwright
from playwright_stealth import Stealth
from deepresearch.config import Config
from deepresearch import selectors as S


class BrowserSession:
    def __init__(self, config: Config):
        self.config = config
        self._pw = None
        self._browser = None
        self._context = None
        self._page = None

    @property
    def page(self):
        return self._page

    async def __aenter__(self):
        self._pw = await async_playwright().start()
        launch_kwargs = {"headless": self.config.headless}
        if self.config.proxy:
            launch_kwargs["proxy"] = {"server": self.config.proxy}
        self._browser = await self._pw.chromium.launch(**launch_kwargs)
        ctx_kwargs = {"locale": self.config.locale, "viewport": {"width": 1280, "height": 900}}
        self._context = await self._browser.new_context(**ctx_kwargs)
        if self.config.proxy is None:
            await self._context.add_cookies([
                {"name": "CONSENT", "value": "YES+cb.20210328-17-p0.en+FX+100",
                 "domain": ".google.com", "path": "/"},
            ])
        self._page = await self._context.new_page()
        stealth = Stealth()
        await stealth.apply_stealth_async(self._page)
        return self

    async def __aexit__(self, *exc):
        if self._context:
            await self._context.close()
        if self._browser:
            await self._browser.close()
        if self._pw:
            await self._pw.stop()

    async def accept_consent(self):
        page = self._page
        for sel in (S.CONSENT_ACCEPT,):
            try:
                await page.click(sel, timeout=3000)
            except Exception:
                pass
        # Verify the consent wall is actually gone; surface a clear error otherwise.
        try:
            html = await page.content()
        except Exception as e:
            raise RuntimeError(f"Could not verify consent wall removal: {e}")
        if any(p in (html or "") for p in S.AI_MODE_CONSENT_PHRASES):
            raise RuntimeError(
                "Consent wall remains after accept attempt; cannot proceed. "
                "Accept manually or check proxy/locale settings."
            )

    async def is_blocked(self) -> bool:
        html = await self._page.content()
        return S.BLOCKED_MARKER in html or S.CAPTCHA_MARKER in html

    async def goto_search(self, query: str):
        # Backwards-compat shim: route to AI Mode (hybrid approach).
        await self.goto_ai_mode(query)

    async def goto_ai_mode(self, query: str):
        from urllib.parse import urlencode
        params = {"udm": "50", "aep": "22", "q": query, "hl": self.config.hl or "en",
                  "gl": self.config.gl or "us"}
        url = "https://www.google.com/search?" + urlencode(params)
        await self._page.goto("https://www.google.com/", wait_until="domcontentloaded")
        await self.accept_consent()
        await asyncio.sleep(2)
        await self._page.goto(url, wait_until="networkidle", timeout=60000)
        await self.accept_consent()
        await asyncio.sleep(3)