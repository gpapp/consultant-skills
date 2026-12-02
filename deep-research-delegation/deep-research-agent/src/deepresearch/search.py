"""Search module: perform one Google AI Mode search and extract a SearchResult."""

import asyncio
import random

from deepresearch import extract, selectors as S
from deepresearch.models import SearchResult


async def _page_content(page):
    content = page.content
    if callable(content):
        result = content()
        if asyncio.iscoroutine(result):
            return await result
        return result
    return content


async def search_once(session, query: str) -> SearchResult:
    # Navigate (hybrid: AI Mode). Fall back to the legacy shim if needed.
    if hasattr(session, "goto_ai_mode"):
        await session.goto_ai_mode(query)
    elif hasattr(session, "goto_search"):
        await session.goto_search(query)

    page = session.page

    # /sorry/ block detection via URL.
    url = getattr(page, "url", "")
    if callable(url):
        result = url()
        if asyncio.iscoroutine(result):
            url = await result
        else:
            url = result
    if not isinstance(url, str):
        url = "" if url is None else str(url)
    if S.SORRY_MARKER in url or "/sorry/" in url:
        return SearchResult(query=query, blocked=True, error="blocked: unusual traffic from this IP")

    html = await _page_content(page)
    if S.BLOCKED_MARKER in html or S.CAPTCHA_MARKER in html or S.SORRY_MARKER in html:
        return SearchResult(query=query, blocked=True, error="blocked: unusual traffic from this IP")

    # Stability wait: body text length unchanged for 3 consecutive 2s checks.
    max_wait = 60
    start = asyncio.get_event_loop().time()
    prev_len = 0
    stable = 0
    while asyncio.get_event_loop().time() - start < max_wait:
        await asyncio.sleep(2)
        try:
            eval_result = page.evaluate("() => document.body.textContent?.length ?? 0")
            if asyncio.iscoroutine(eval_result):
                eval_result = await eval_result
            cur_len = int(eval_result)
        except Exception:
            break
        if cur_len == prev_len:
            stable += 1
            if stable >= 3:
                break
        else:
            stable = 0
        prev_len = cur_len

    html = await _page_content(page)
    url = getattr(page, "url", url)
    if not isinstance(url, str):
        url = "" if url is None else str(url)
    if S.SORRY_MARKER in url or "/sorry/" in url:
        return SearchResult(query=query, blocked=True, error="blocked: unusual traffic from this IP")
    if S.BLOCKED_MARKER in html or S.CAPTCHA_MARKER in html or S.SORRY_MARKER in html:
        return SearchResult(query=query, blocked=True, error="blocked: unusual traffic from this IP")

    res = extract.extract_ai_mode(html, query)

    config = getattr(session, "config", None)
    delay = getattr(config, "min_delay_s", 0) if config is not None else 0
    if delay:
        # Vary the gap between requests so the cadence is not a fixed bot signature.
        # Never go below the configured minimum; upper bound is twice the minimum.
        await asyncio.sleep(random.uniform(delay, delay * 2))
    return res
