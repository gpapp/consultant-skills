import asyncio
from unittest.mock import AsyncMock, MagicMock

import pytest

from deepresearch.config import load_config
from deepresearch.models import SearchResult, AIOverview, Citation
from deepresearch.research import expand_candidates, dedupe_sources, run_research


def test_expand_candidates_dedupes():
    r = SearchResult(query="q", ai_overview=AIOverview(),
        people_also_ask=["a?", "b?"], related_searches=["a?", "c"])
    assert expand_candidates(r) == ["a?", "b?", "c"]


def test_expand_candidates_empty():
    r = SearchResult(query="q", ai_overview=AIOverview())
    assert expand_candidates(r) == []


def test_dedupe_sources_by_normalized_url():
    srcs = [Citation(title="t1", url="https://x.com/p?utm_source=y"),
            Citation(title="t2", url="https://x.com/p?utm_source=z")]
    out = dedupe_sources(srcs)
    assert len(out) == 1


def test_dedupe_sources_keeps_distinct():
    srcs = [Citation(title="t1", url="https://x.com/p"),
            Citation(title="t2", url="https://y.com/p")]
    out = dedupe_sources(srcs)
    assert len(out) == 2


def test_dedupe_sources_handles_empty():
    assert dedupe_sources([]) == []


async def test_run_research_terminates_and_collects():
    async def fake_search(session, q):
        return SearchResult(query=q, ai_overview=AIOverview(text_markdown="ans", present=True),
            people_also_ask=["follow?"], related_searches=[])
    cfg = load_config(max_queries=5, depth=1, min_delay_s=0)
    report = await run_research(cfg, "topic", search_fn=fake_search)
    assert "topic" in report.queries_run or report.queries_run
    assert len(report.ai_overviews) >= 1
    assert len(report.queries_run) <= 5


async def test_run_research_depth_zero_no_expansion():
    async def fake_search(session, q):
        return SearchResult(query=q, ai_overview=AIOverview(text_markdown="ans", present=True),
            people_also_ask=["follow?"], related_searches=[])
    cfg = load_config(max_queries=10, depth=0, min_delay_s=0)
    report = await run_research(cfg, "topic", search_fn=fake_search)
    assert report.queries_run == ["topic"]


async def test_run_research_max_queries_cap():
    counter = {"n": 0}

    async def fake_search(session, q):
        counter["n"] += 1
        return SearchResult(query=q, ai_overview=AIOverview(text_markdown="ans", present=True),
            people_also_ask=[f"q{counter['n']}?"], related_searches=[])

    cfg = load_config(max_queries=2, depth=5, min_delay_s=0)
    report = await run_research(cfg, "topic", search_fn=fake_search)
    assert len(report.queries_run) == 2


async def test_run_research_dedupes_cyclic():
    async def fake_search(session, q):
        return SearchResult(query=q, ai_overview=AIOverview(text_markdown="ans", present=True),
            people_also_ask=["topic"], related_searches=[])
    cfg = load_config(max_queries=10, depth=2, min_delay_s=0)
    report = await run_research(cfg, "topic", search_fn=fake_search)
    assert report.queries_run.count("topic") == 1


async def test_run_research_blocked_aborts():
    calls = []

    async def fake_search(session, q):
        calls.append(q)
        if q == "topic":
            return SearchResult(query=q, ai_overview=AIOverview(text_markdown="ans", present=True),
                people_also_ask=["follow?"], related_searches=[], blocked=False)
        return SearchResult(query=q, blocked=True, error="blocked")

    cfg = load_config(max_queries=10, depth=2, min_delay_s=0)
    report = await run_research(cfg, "topic", search_fn=fake_search)
    # after blocked follow-up, should stop
    assert "follow?" in report.queries_run
    # ensure didn't run beyond
    assert len(calls) <= 3


async def test_run_research_progress_called():
    seen = []

    def progress(q):
        seen.append(q)

    async def fake_search(session, q):
        return SearchResult(query=q, ai_overview=AIOverview(text_markdown="ans", present=True))

    cfg = load_config(max_queries=3, depth=0, min_delay_s=0)
    await run_research(cfg, "topic", search_fn=fake_search, progress=progress)
    assert seen == ["topic"]


async def test_run_research_session_passed_to_search_fn():
    sess = MagicMock()
    received = []

    async def fake_search(session, q):
        received.append(session)
        return SearchResult(query=q, ai_overview=AIOverview(text_markdown="ans", present=True))

    cfg = load_config(max_queries=1, depth=0, min_delay_s=0)
    await run_research(cfg, "topic", session=sess, search_fn=fake_search)
    assert received == [sess]


async def test_run_research_default_search_fn_uses_session():
    import deepresearch.research as R
    sess = MagicMock()
    called = []

    async def fake(session, q):
        called.append((session, q))
        return SearchResult(query=q, ai_overview=AIOverview(text_markdown="ans", present=True))

    orig = R.search_mod.search_once
    R.search_mod.search_once = fake
    try:
        cfg = load_config(max_queries=1, depth=0, min_delay_s=0)
        report = await run_research(cfg, "topic", session=sess)
        assert called == [(sess, "topic")]
    finally:
        R.search_mod.search_once = orig


async def test_run_research_async_progress():
    seen = []

    async def progress(q):
        seen.append(q)

    async def fake_search(session, q):
        return SearchResult(query=q, ai_overview=AIOverview(text_markdown="ans", present=True))

    cfg = load_config(max_queries=1, depth=0, min_delay_s=0)
    await run_research(cfg, "topic", search_fn=fake_search, progress=progress)
    assert seen == ["topic"]

async def test_run_research_records_exception_in_limits():
    async def fake_search(session, q):
        raise ValueError("boom")

    cfg = load_config(max_queries=2, depth=0, min_delay_s=0)
    report = await run_research(cfg, "topic", search_fn=fake_search)
    assert report.failed is True
    assert any("boom" in l for l in report.limits)
    assert any("Search failed" in l for l in report.limits)


async def test_run_research_records_blocked_in_limits():
    async def fake_search(session, q):
        return SearchResult(query=q, blocked=True, error="blocked: unusual traffic")

    cfg = load_config(max_queries=2, depth=0, min_delay_s=0)
    report = await run_research(cfg, "topic", search_fn=fake_search)
    assert report.blocked is True
    assert any("Blocked" in l or "blocked" in l.lower() for l in report.limits)
