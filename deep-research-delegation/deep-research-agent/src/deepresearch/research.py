"""Research orchestration: level-based BFS expansion over search results."""

import asyncio
from datetime import datetime
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from deepresearch import search as search_mod
from deepresearch.config import Config
from deepresearch.models import Citation, ResearchReport, SearchResult


TRACKING = {"utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
            "gclid", "fbclid", "ref", "source"}


def _normalize_url(url):
    if url is None:
        url = ""
    url = str(url)
    p = urlparse(url)
    qs = [(k, v) for k, v in parse_qsl(p.query) if k not in TRACKING]
    return urlunparse((p.scheme, p.netloc, p.path, p.params, urlencode(qs), ""))


def dedupe_sources(sources):
    seen = set()
    out = []
    for c in sources or []:
        key = _normalize_url(getattr(c, "url", c))
        if key in seen:
            continue
        seen.add(key)
        out.append(c)
    return out


def expand_candidates(result: SearchResult) -> list[str]:
    # Expansion candidates come from model followups (related_searches),
    # not from browser "people also ask" scraping.
    cands = list(getattr(result, "related_searches", []) or [])
    out = []
    for c in cands:
        if c and c not in out:
            out.append(c)
    return out


async def _maybe_await(value):
    if asyncio.iscoroutine(value):
        return await value
    return value


async def run_research(config, topic, session=None, search_fn=None, progress=None):
    if search_fn is None:
        search_fn = lambda q: search_mod.search_once(config, q)

    started = datetime.now()
    queries_run = []
    ai_overviews = []
    sources = []
    paa_all = []
    related_all = []
    processed = set()
    queued = {topic}
    queue = [(topic, 0)]

    limits = []
    errors = []
    blocked = False
    failed = False

    while queue and len(queries_run) < getattr(config, "max_queries", 20):
        q, level = queue.pop(0)
        if q in processed:
            continue
        processed.add(q)
        queries_run.append(q)

        if progress is not None:
            try:
                await _maybe_await(progress(q))
            except Exception:
                pass

        res = None
        try:
            res = await search_fn(q)
        except Exception as e:
            failed = True
            msg = f"Search failed for query {q!r}: {type(e).__name__}: {e}"
            errors.append(msg)
            limits.append(msg)

        is_blocked = False
        if res is not None:
            if getattr(res, "blocked", False):
                is_blocked = True
                blocked = True
                err = getattr(res, "error", None) or "blocked by Google"
                msg = f"Blocked on query {q!r}: {err}. Use a residential proxy or different IP."
                errors.append(msg)
                limits.append(msg)
            elif getattr(res, "error", None):
                failed = True
                msg = f"Error on query {q!r}: {res.error}"
                errors.append(msg)
                limits.append(msg)
            else:
                ao = getattr(res, "ai_overview", None)
                if ao is not None and getattr(ao, "present", False):
                    ai_overviews.append(ao)
                for s in getattr(res, "organic", []) or []:
                    sources.append(s)
                if ao is not None:
                    for c in getattr(ao, "citations", []) or []:
                        sources.append(c)
                for p in getattr(res, "people_also_ask", []) or []:
                    if p not in paa_all:
                        paa_all.append(p)
                for r in getattr(res, "related_searches", []) or []:
                    if r not in related_all:
                        related_all.append(r)

                depth = getattr(config, "depth", 0)
                if level < depth and not is_blocked:
                    for cand in expand_candidates(res):
                        if cand not in processed and cand not in queued:
                            queued.add(cand)
                            queue.append((cand, level + 1))

        if is_blocked:
            break

        delay = getattr(config, "min_delay_s", 0) or 0
        if delay:
            await asyncio.sleep(delay)

    sources = dedupe_sources(sources)

    max_q = getattr(config, "max_queries", None)
    if max_q is not None and len(queries_run) >= max_q:
        limits.append(f"Reached max_queries={max_q}")

    report = ResearchReport(
        topic=topic,
        started_at=started,
        queries_run=queries_run,
        ai_overviews=ai_overviews,
        sources=sources,
        people_also_ask=paa_all,
        related_searches=related_all,
        limits=limits,
        blocked=blocked,
        failed=failed,
        errors=errors,
    )
    return report
