import asyncio
import importlib
import os

from deepresearch.config import Config


def check_playwright_import():
    try:
        importlib.import_module("playwright.async_api")
        return {"name": "playwright", "ok": True, "detail": "importable"}
    except Exception as e:
        return {"name": "playwright", "ok": False, "detail": str(e)}


def check_browser_binary():
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            b = p.chromium.executable_path
            ok = os.path.exists(b)
            return {"name": "chromium-binary", "ok": ok, "detail": b}
    except Exception as e:
        return {"name": "chromium-binary", "ok": False, "detail": str(e)}


async def _await_if_needed(value):
    if asyncio.iscoroutine(value):
        return await value
    return value


async def run_doctor(config: Config) -> list[dict]:
    browser_check = await asyncio.to_thread(check_browser_binary)
    checks = [check_playwright_import(), browser_check]
    try:
        from deepresearch.browser import BrowserSession

        async with BrowserSession(config) as sess:
            goto = sess.page.goto
            result = goto("https://www.google.com/", wait_until="domcontentloaded")
            await _await_if_needed(result)
            blocked = await _await_if_needed(sess.is_blocked())
            checks.append(
                {
                    "name": "google-reachable",
                    "ok": not bool(blocked),
                    "detail": "blocked" if blocked else "ok",
                }
            )
    except Exception as e:
        checks.append({"name": "google-reachable", "ok": False, "detail": str(e)})
    return checks
