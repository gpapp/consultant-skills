import asyncio
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from deepresearch.config import load_config
from deepresearch.models import AIOverview, ResearchReport, SearchResult
from deepresearch.session import run_session


@pytest.mark.asyncio
async def test_search_uses_search_once():
    cfg = load_config(api_key="k", min_delay_s=0)
    calls = []

    async def fake_search(q):
        calls.append(q)
        return SearchResult(query=q, ai_overview=AIOverview(text_markdown="ans", present=True))

    inputs = iter(["search hello", "exit"])

    def inp(prompt=None):
        return next(inputs)

    pr = MagicMock()
    await run_session(cfg, search_fn=fake_search, inp=inp, pr=pr)
    assert calls == ["hello"]


@pytest.mark.asyncio
async def test_follow_sends_prior_history_to_query_gemini():
    cfg = load_config(api_key="k", min_delay_s=0)

    async def fake_search(q):
        return SearchResult(query=q, ai_overview=AIOverview(text_markdown="ans", present=True))

    qg = AsyncMock(return_value={"answer": "follow ans", "citations": [], "followups": []})
    inputs = iter(["search hello", "follow there", "exit"])

    def inp(prompt=None):
        return next(inputs)

    pr = MagicMock()
    with patch("deepresearch.session.query_gemini", qg):
        await run_session(cfg, search_fn=fake_search, inp=inp, pr=pr)
    assert qg.await_count == 1
    args, kwargs = qg.call_args
    history = kwargs.get("history")
    if history is None and len(args) >= 3:
        history = args[2]
    assert history is not None
    assert any("ans" in str(t) for t in history)


@pytest.mark.asyncio
async def test_export_writes_research_report():
    cfg = load_config(api_key="k", min_delay_s=0)

    async def fake_search(q):
        return SearchResult(query=q, ai_overview=AIOverview(text_markdown="ans", present=True))

    captured = {}

    def fake_write(report, path):
        captured["report"] = report
        captured["path"] = Path(path)

    inputs = iter(["search hello", "export out.md", "exit"])

    def inp(prompt=None):
        return next(inputs)

    pr = MagicMock()
    await run_session(cfg, search_fn=fake_search, write_fn=fake_write, inp=inp, pr=pr)
    assert isinstance(captured["report"], ResearchReport)
    assert captured["path"].name == "out.md"


@pytest.mark.asyncio
async def test_exit_quits_without_error():
    cfg = load_config(api_key="k", min_delay_s=0)
    inputs = iter(["exit"])
    def inp(prompt=None):
        return next(inputs)
    pr = MagicMock()
    await run_session(cfg, inp=inp, pr=pr)


@pytest.mark.asyncio
async def test_monkeypatched_input_supported():
    cfg = load_config(api_key="k", min_delay_s=0)
    inputs = iter(["exit"])
    import deepresearch.session as s
    s.input = lambda prompt=None: next(inputs)
    try:
        await run_session(cfg, pr=MagicMock())
    finally:
        s.input = __builtins__.input if hasattr(__builtins__, "input") else s._original_builtin_input
