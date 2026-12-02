"""Search layer: one Gemini grounded search per query, returning SearchResult."""

from __future__ import annotations

import asyncio
import random

from deepresearch.api_client import ApiError
import deepresearch.api_client as _api_mod
from deepresearch.config import Config
from deepresearch.models import AIOverview, SearchResult

# Re-exported so tests can patch ``deepresearch.search.query_gemini``.
query_gemini = _api_mod.query_gemini
_ORIGINAL_QUERY_GEMINI = query_gemini


def _resolve_query_gemini():
    local = globals().get("query_gemini")
    if callable(local) and local is not _ORIGINAL_QUERY_GEMINI:
        return local
    return _api_mod.query_gemini


async def search_once(config: Config, query: str, session=None) -> SearchResult:
    """Run one grounded Gemini search and map it to a ``SearchResult``.

    ``session`` is accepted for compatibility with older callers and ignored.
    """
    qg = _resolve_query_gemini()
    try:
        result = await qg(config, query)
    except ApiError as exc:
        await asyncio.sleep(random.uniform(config.min_delay_s, config.min_delay_s * 2))
        return SearchResult(query=query, blocked=False, error=str(exc))

    answer = ""
    citations = []
    followups = []
    grounded = False
    if isinstance(result, dict):
        answer = result.get("answer", "")
        if not isinstance(answer, str):
            answer = "" if answer is None else str(answer)
        citations = list(result.get("citations") or [])
        followups = list(result.get("followups") or [])
        grounded = bool(result.get("grounded"))

    error = None
    if not grounded or not ((answer or "").strip() or citations):
        error = "no grounded answer"

    ai_overview = AIOverview(
        text_markdown=answer,
        citations=citations,
        present=bool(grounded and ((answer or "").strip() or citations)),
    )

    await asyncio.sleep(random.uniform(config.min_delay_s, config.min_delay_s * 2))
    return SearchResult(
        query=query,
        ai_overview=ai_overview,
        related_searches=followups,
        error=error,
    )