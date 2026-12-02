from datetime import datetime

from deepresearch.models import ResearchReport, AIOverview, Citation
from deepresearch.report import render_report, write_report


def test_render_contains_sections():
    rep = ResearchReport(
        topic="web scraping",
        started_at=datetime(2026, 12, 2, 5, 0, 0),
        queries_run=["web scraping"],
        ai_overviews=[AIOverview(text_markdown="Google says X", present=True)],
        sources=[Citation(title="Src", url="https://example.com")],
        people_also_ask=["What is X?"],
        related_searches=["web scraping tools"],
        limits=[],
    )
    md = render_report(rep)
    assert "# Deep Research: web scraping" in md
    assert "Google says X" in md
    assert "https://example.com" in md
    assert "What is X?" in md
    assert "web scraping tools" in md


def test_write_report_writes_file(tmp_path):
    rep = ResearchReport(
        topic="web scraping",
        started_at=datetime(2026, 12, 2, 5, 0, 0),
        queries_run=["web scraping"],
        ai_overviews=[],
        sources=[],
        people_also_ask=[],
        related_searches=[],
        limits=[],
    )
    out = tmp_path / "sub" / "report.md"
    result = write_report(rep, out)
    assert result == out
    assert out.exists()
    assert "Deep Research: web scraping" in out.read_text(encoding="utf-8")


def test_render_empty_ai_overview_placeholder():
    rep = ResearchReport(
        topic="t",
        started_at=datetime(2026, 12, 2, 5, 0, 0),
        queries_run=[],
        ai_overviews=[AIOverview(text_markdown="", present=False)],
        sources=[],
        people_also_ask=[],
        related_searches=[],
        limits=[],
    )
    md = render_report(rep)
    assert "_(no AI Overview)_" in md


def test_render_ai_overview_citations_and_source_snippet():
    rep = ResearchReport(
        topic="t",
        started_at=datetime(2026, 12, 2, 5, 0, 0),
        queries_run=["q"],
        ai_overviews=[AIOverview(text_markdown="ans", present=True,
                                citations=[Citation(title="C", url="https://c.com")])],
        sources=[Citation(title="S", url="https://s.com", snippet="snip")],
        people_also_ask=[],
        related_searches=[],
        limits=["cap reached"],
    )
    md = render_report(rep)
    assert "[C](https://c.com)" in md
    assert "https://s.com" in md
    assert "snip" in md
    assert "cap reached" in md
    assert "Limits / notes" in md
    assert "Methodology" in md
