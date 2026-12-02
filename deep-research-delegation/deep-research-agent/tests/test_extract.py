from pathlib import Path
from deepresearch.extract import extract_ai_mode as extract_all, is_blocked, html_to_markdown

FIX = Path(__file__).parent / "fixtures"

def load(name):
    return (FIX / name).read_text(encoding="utf-8")

def test_extract_ai_overview_present():
    r = extract_all(load("ai_overview_present.html"), "q")
    assert r.ai_overview.present is True
    assert "web scraping" in r.ai_overview.text_markdown.lower()
    assert len(r.ai_overview.citations) >= 1
    assert len(r.people_also_ask) == 2
    assert len(r.related_searches) == 2
    assert len(r.organic) >= 2

def test_extract_ai_overview_absent():
    r = extract_all(load("ai_overview_absent.html"), "q")
    assert r.ai_overview.present is False
    assert len(r.organic) >= 2

def test_is_blocked():
    assert is_blocked(load("blocked.html")) is True
    assert is_blocked(load("ai_overview_present.html")) is False

def test_html_to_markdown_basic():
    assert "hello" in html_to_markdown("<p>hello <b>world</b></p>").lower()
