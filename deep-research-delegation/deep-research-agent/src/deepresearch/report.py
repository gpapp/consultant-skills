"""Markdown report rendering for research results."""

from pathlib import Path

from deepresearch.models import ResearchReport


def render_report(report: ResearchReport) -> str:
    lines = []
    lines.append(f"# Deep Research: {report.topic}")
    lines.append("")
    started = getattr(report, "started_at", None)
    lines.append(f"_Generated: {started.isoformat() if started is not None else ''}_")
    lines.append("")
    lines.append("## Queries run")
    for q in (report.queries_run or []):
        lines.append(f"- {q}")
    lines.append("")
    lines.append("## AI Overview answers (Google)")
    for i, ao in enumerate(report.ai_overviews or [], 1):
        lines.append(f"### Answer {i}")
        lines.append((ao.text_markdown or "") or "_(no AI Overview)_")
        if getattr(ao, "citations", None):
            lines.append("")
            lines.append("Citations:")
            for c in ao.citations:
                lines.append(f"- [{c.title}]({c.url})")
        lines.append("")
    lines.append("## Sources (deduped)")
    for s in (report.sources or []):
        snippet = getattr(s, "snippet", "") or ""
        lines.append(f"- [{s.title}]({s.url})" + (f" — {snippet}" if snippet else ""))
    lines.append("")
    lines.append("## People Also Ask")
    for q in (report.people_also_ask or []):
        lines.append(f"- {q}")
    lines.append("")
    lines.append("## Related searches")
    for q in (report.related_searches or []):
        lines.append(f"- {q}")
    lines.append("")
    limits = report.limits or []
    blocked = bool(getattr(report, "blocked", False))
    failed = bool(getattr(report, "failed", False))
    errors = getattr(report, "errors", None) or []
    if limits or blocked or failed or errors:
        lines.append("## Limits / notes")
        if blocked:
            lines.append("- Blocked: true")
        if failed:
            lines.append("- Failed: true")
        for err in errors:
            lines.append(f"- Error: {err}")
        for lim in limits:
            lines.append(f"- {lim}")
        lines.append("")
    lines.append("## Methodology")
    lines.append(
        "Generated using the Gemini API with the `google_search` grounding tool. "
        "Evidence is limited to Gemini's grounded answers and returned citations."
    )
    return "\n".join(lines)


def write_report(report, path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_report(report), encoding="utf-8")
    return path
