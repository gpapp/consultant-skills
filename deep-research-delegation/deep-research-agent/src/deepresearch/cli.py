"""Command-line interface for deepresearch."""

import asyncio
import sys
from pathlib import Path
from typing import Optional

import typer

from deepresearch import browser as browser_mod
from deepresearch import config as config_mod
from deepresearch import doctor as doctor_mod
from deepresearch import research as research_mod
from deepresearch import report as report_mod
from deepresearch import session as session_mod
from deepresearch.config import load_config as _load_config_imported
from deepresearch.browser import BrowserSession as _BrowserSession_imported
from deepresearch.research import run_research as _run_research_imported
from deepresearch.report import write_report as _write_report_imported
from deepresearch.doctor import run_doctor as _run_doctor_imported
from deepresearch.session import run_session as _run_session_imported

# Keep these names in the module namespace so callers/tests can patch them
# (mirrors the names the plan's snippet imports directly).
load_config = _load_config_imported
BrowserSession = _BrowserSession_imported
run_research = _run_research_imported
write_report = _write_report_imported
run_doctor = _run_doctor_imported
run_session = _run_session_imported
doctor = doctor_mod

app = typer.Typer(help="Deep research via Google web search AI")


def _resolve(name, module, original):
    """Resolve a dependency, honouring patches on either cli or its module."""
    cli_mod = sys.modules.get("deepresearch.cli")
    if cli_mod is not None:
        val = cli_mod.__dict__.get(name)
        if val is not None and val is not original:
            return val
    val = getattr(module, name, None)
    if val is not None:
        return val
    return original


@app.command()
def research(
    topic: str,
    depth: Optional[int] = typer.Option(None, help="Expansion depth"),
    max_queries: Optional[int] = typer.Option(None, help="Max queries"),
    proxy: Optional[str] = typer.Option(None, help="Proxy URL"),
    headless: Optional[bool] = typer.Option(None, help="Headless browser"),
    out: Optional[Path] = typer.Option(None, help="Output file path"),
    locale: Optional[str] = typer.Option(None, help="Locale"),
):
    cfg_loader = _resolve("load_config", config_mod, _load_config_imported)
    overrides = {}
    if depth is not None:
        overrides["depth"] = depth
    if max_queries is not None:
        overrides["max_queries"] = max_queries
    if proxy is not None:
        overrides["proxy"] = proxy
    if headless is not None:
        overrides["headless"] = headless
    if locale is not None:
        overrides["locale"] = locale
    cfg = cfg_loader(**overrides)

    bs_cls = _resolve("BrowserSession", browser_mod, _BrowserSession_imported)
    rr = _resolve("run_research", research_mod, _run_research_imported)
    wr = _resolve("write_report", report_mod, _write_report_imported)

    async def main():
        async with bs_cls(cfg) as sess:
            report = await rr(cfg, topic, session=sess)
        if out is None:
            slug = topic.lower().replace(" ", "-")[:40]
            from datetime import datetime
            ts = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
            out_path = cfg.output_dir / f"{slug}-{ts}.md"
        else:
            out_path = out
        wr(report, out_path)
        typer.echo(f"Report written: {out_path}")

        failed = False
        if getattr(report, "blocked", False) or getattr(report, "failed", False):
            failed = True
        if getattr(report, "errors", None):
            failed = True
        limits = getattr(report, "limits", None) or []
        for lim in limits:
            low = str(lim).lower()
            if ("block" in low) or ("fail" in low) or ("error" in low):
                failed = True
                break
        return failed

    failed = asyncio.run(main())
    if failed:
        typer.echo(
            "Run failed or was blocked by Google. "
            "Try a residential proxy (DEEPRESEARCH_PROXY), increase "
            "DEEPRESEARCH_MIN_DELAY, or run from a different IP.",
            err=True,
        )
        raise typer.Exit(code=1)


@app.command()
def doctor():
    cfg_loader = _resolve("load_config", config_mod, _load_config_imported)
    cfg = cfg_loader()

    rd = _resolve("run_doctor", doctor_mod, _run_doctor_imported)
    # also honour a patched cli.run_doctor alias
    cli_mod = sys.modules.get("deepresearch.cli")
    if cli_mod is not None:
        alias = cli_mod.__dict__.get("run_doctor")
        if alias is not None and alias is not run_doctor:
            rd = alias

    checks = asyncio.run(rd(cfg))
    for c in checks:
        status = "OK" if c["ok"] else "FAIL"
        typer.echo(f"[{status}] {c['name']}: {c['detail']}")


@app.command()
def session(
    locale: Optional[str] = typer.Option(None, help="Locale"),
    proxy: Optional[str] = typer.Option(None, help="Proxy URL"),
    headless: Optional[bool] = typer.Option(None, help="Headless browser"),
):
    cfg_loader = _resolve("load_config", config_mod, _load_config_imported)
    overrides = {}
    if locale is not None:
        overrides["locale"] = locale
    if proxy is not None:
        overrides["proxy"] = proxy
    if headless is not None:
        overrides["headless"] = headless
    cfg = cfg_loader(**overrides)

    rs = _resolve("run_session", session_mod, _run_session_imported)
    asyncio.run(rs(cfg))
