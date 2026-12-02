"""Interactive session REPL keeping one browser context.

Note: `follow <q>` runs a fresh query reusing the same browser session; it does not resume Google's AI Mode thread."""

import asyncio
import builtins
import sys
from datetime import datetime
from pathlib import Path

from deepresearch import browser as browser_mod
from deepresearch import report as report_mod
from deepresearch import search as search_mod
from deepresearch.browser import BrowserSession as _BrowserSession_imported
from deepresearch.config import Config
from deepresearch.models import ResearchReport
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
        # Avoid pytest's captured stdin shim.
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

# Patchable module-level aliases (mirrors cli.py pattern).
BrowserSession = _BrowserSession_imported
search_once = _search_once_imported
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


async def _run_loop(config, sess, search_fn, write_fn, inp, pr, collected):
    pr("Deep research session. Commands: search <q> | follow <q> (runs a new query in the same browser session; "
       "does NOT resume Google's AI Mode thread) | export [file] | exit")
    while True:
        try:
            line = inp("dr> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not line:
            continue
        if line == "exit":
            break
        if line.startswith("search "):
            q = line[len("search "):]
            res = await _maybe_await(search_fn(sess, q))
            collected.append(res)
            ao = getattr(res, "ai_overview", None)
            text = getattr(ao, "text_markdown", None) if ao is not None else None
            pr(text or "(no AI Overview)")
            paa = _as_list(getattr(res, "people_also_ask", None))
            if paa:
                pr("PAA:", "; ".join(paa))
        elif line.startswith("follow "):
            q = line[len("follow "):]
            res = await _maybe_await(search_fn(sess, q))
            collected.append(res)
            ao = getattr(res, "ai_overview", None)
            text = getattr(ao, "text_markdown", None) if ao is not None else None
            pr(text or "(no AI Overview)")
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
            write_fn(rep, out)
            pr(f"exported {out}")
        else:
            pr("unknown command")


async def run_session(config, session=None, search_fn=None, write_fn=None,
                      input_fn=None, print_fn=None):
    bs_cls = _resolve("BrowserSession", browser_mod, _BrowserSession_imported)
    so = search_fn if search_fn is not None else _resolve("search_once", search_mod, _search_once_imported)
    wr = write_fn if write_fn is not None else _resolve("write_report", report_mod, _write_report_imported)
    inp = input_fn if input_fn is not None else _current_input()
    pr = print_fn if print_fn is not None else _current_print()

    collected = []

    async def loop(sess):
        await _run_loop(config, sess, so, wr, inp, pr, collected)

    if session is not None:
        await loop(session)
        return

    async with bs_cls(config) as sess:
        await loop(sess)
