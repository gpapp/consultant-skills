from datetime import datetime
from deepresearch.models import Citation, AIOverview, SearchResult, ResearchReport

def test_citation_defaults():
    c = Citation(title="t", url="https://x.com")
    assert c.snippet == ""

def test_search_result_blocked_flag():
    r = SearchResult(query="q", ai_overview=AIOverview(), blocked=True)
    assert r.blocked is True
    assert r.people_also_ask == []

def test_report_sources_dedup_not_here():
    rep = ResearchReport(topic="t", started_at=datetime.now(), queries_run=["q"], ai_overviews=[], sources=[], people_also_ask=[], related_searches=[], limits=[])
    assert rep.topic == "t"
