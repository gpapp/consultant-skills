"""Interactive session REPL using Gemini chat history.

`search <q>` runs a grounded search via `search_once` and records the
query/answer turn in the session history. `follow <q>` sends the prior
history to `query_gemini` as a multi-turn chat turn and appends the new
user turn plus assistant answer. `export [file]` writes a ResearchReport.
"""

from __future__ import annotations

import asyncio
import builtins
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

from deepresearch import api_client as api_mod
from deepresearch import report as report_mod
from deepresearch import search as search_mod
from deepresearch.api_client import ApiError
from deepresearch.api_client import query_gemini as _query_gemini_imported
from deepresearch.config import Config
from deepresearch.models import AIOverview, Citation, ResearchReport, SearchResult
from deepresearch.report import write_report as _write_report_imported
from deepresearch.search import search_once as _search_once_imported

# Expose builtins as module attributes so they can be patched in tests.
_original_builtin_input = builtins.input
_original_builtin_print = builtins.print
input = builtins.input
print = builtins.print
_original_module_input = input
_original_module_print = print


def _current_input():
    mod = sys.modules.get("deepresearch.session")
    attr = mod.__dict__.get("input") if mod is not None else None
    if attr is not None and attr is not _original_module_input:
        return attr
    if builtins.input is not _original_builtin_input:
        cls_name = type(builtins.input).__name__
        if "DontReadFromInput" not in cls_name:
            return builtins.input
    return _original_module_input


def _current_print():
    mod = sys.modules.get("deepresearch.session")
    attr = mod.__dict__.get("print") if mod is not None else None
    if attr is not None and attr is not _original_module_print:
        return attr
    return builtins.print


# Patchable module-level aliases.
search_once = _search_once_imported
query_gemini = _query_gemini_imported
write_report = _write_report_imported


def _resolve(name, module, original):
    mod = sys.modules.get("deepresearch.session")
    if mod is not None:
        val = mod.__dict__.get(name)
        if val is not None and val is not original:
            return val
    val = getattr(module, name, None)
    if val is not None:
        return val
    return original


async def _maybe_await(value):
    if asyncio.iscoroutine(value):
        return await value
    return value


def _as_list(value):
    if isinstance(value, (list, tuple)):
        return list(value)
    return []


def _call_input(inp, prompt):
    try:
        return inp(prompt)
    except TypeError:
        return inp()


async def _call_input_async(inp, prompt):
    return await _maybe_await(_call_input(inp, prompt))


async def _pr(pr, *args, **kwargs):
    await _maybe_await(pr(*args, **kwargs))


def _to_citations(value):
    out = []
    for c in value or []:
        if isinstance(c, Citation):
            out.append(c)
        elif isinstance(c, dict):
            out.append(Citation(title=c.get("title") or c.get("name") or "",
                                url=c.get("url") or c.get("uri") or ""))
        else:
            out.append(Citation(title=str(c), url=""))
    return out


def _extract_answer(result):
    if isinstance(result, dict):
        answer = result.get("answer", "")
        if not isinstance(answer, str):
            answer = "" if answer is None else str(answer)
        return answer, result
    # SearchResult-like
    ao = getattr(result, "ai_overview", None)
    if ao is not None:
        text = getattr(ao, "text_markdown", None)
        if isinstance(text, str):
            return text, result
    return "", result


async def _run_loop(config, search_fn, write_fn, qg, inp, pr, history, collected):
    await _pr(pr, "Deep research session. Commands: search <q> | follow <q> | export [file] | exit")
    while True:
        try:
            raw = await _call_input_async(inp, "dr> ")
        except (EOFError, KeyboardInterrupt):
            break
        if raw is None:
            break
        line = str(raw).strip()
        if not line:
            continue
        if line == "exit":
            break
        if line.startswith("search "):
            q = line[len("search "):].strip()
            res = await _maybe_await(search_fn(q))
            collected.append(res)
            answer, _ = _extract_answer(res)
            ao = getattr(res, "ai_overview", None)
            text = getattr(ao, "text_markdown", None) if ao is not None else None
            await _pr(pr, text if (isinstance(text, str) and text.strip()) else (answer or "(no AI Overview)"))
            paa = _as_list(getattr(res, "people_also_ask", None))
            if paa:
                await _pr(pr, "PAA:", "; ".join(paa))
            # record turn
            history.append({"role": "user", "content": q})
            history.append({"role": "assistant", "content": answer if answer is not None else ""})
        elif line.startswith("follow "):
            q = line[len("follow "):].strip()
            prior = list(history)
            result = await _maybe_await(qg(config, q, prior))
            answer = ""
            citations = []
            followups = []
            if isinstance(result, dict):
                answer = result.get("answer", "")
                if not isinstance(answer, str):
                    answer = "" if answer is None else str(answer)
                citations = _to_citations(result.get("citations"))
                followups = list(result.get("followups") or [])
            # append collected pseudo-result for export
            ao = AIOverview(text_markdown=answer, citations=citations, present=bool((answer or "").strip() or citations))
            sr = SearchResult(query=q, ai_overview=ao, related_searches=followups)
            collected.append(sr)
            await _pr(pr, answer or "(no answer)")
            history.append({"role": "user", "content": q})
            history.append({"role": "assistant", "content": answer})
        elif line.startswith("export"):
            parts = line.split()
            out = Path(parts[1]) if len(parts) > 1 else Path("session-report.md")
            rep = ResearchReport(
                topic="session",
                started_at=datetime.now(),
                queries_run=[getattr(r, "query", None) for r in collected],
                ai_overviews=[getattr(r, "ai_overview", None) for r in collected],
                sources=[s for r in collected for s in _as_list(getattr(r, "organic", None))],
                people_also_ask=[q for r in collected for q in _as_list(getattr(r, "people_also_ask", None))],
                related_searches=[q for r in collected for q in _as_list(getattr(r, "related_searches", None))],
            )
            # add citations from ai overviews to sources? keep old behavior (organic only)
            await _maybe_await(write_fn(rep, out))
            await _pr(pr, f"exported {out}")
        else:
            await _pr(pr, "unknown command")


async def run_session(config, session=None, search_fn=None, write_fn=None,
                      inp=None, pr=None, input_fn=None, print_fn=None):
    # session is accepted for compatibility and ignored.
    if inp is None and input_fn is not None:
        inp = input_fn
    if pr is None and print_fn is not None:
        pr = print_fn
    if inp is None:
        inp = _current_input()
    if pr is None:
        pr = _current_print()
    if not callable(inp):
        _it = iter(inp)
        inp = lambda prompt=None, _it=_it: next(_it)

    so = search_fn
    if so is None:
        resolved = _resolve("search_once", search_mod, _search_once_imported)
        so = lambda q: resolved(config, q)
    wr = write_fn
    if wr is None:
        wr = _resolve("write_report", report_mod, _write_report_imported)
    qg = _resolve("query_gemini", api_mod, _query_gemini_imported)

    history: list[dict] = []
    collected = []

    await _run_loop(config, so, wr, qg, inp, pr, history, collected)
