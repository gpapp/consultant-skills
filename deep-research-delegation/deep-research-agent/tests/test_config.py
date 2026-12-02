import os
from deepresearch.config import Config, load_config

def test_defaults():
    c = load_config()
    assert c.headless is True
    assert c.min_delay_s == 5.0
    assert c.max_queries == 20
    assert c.depth == 2
    assert c.hl == "en" and c.gl == "us"

def test_env_override(monkeypatch):
    monkeypatch.setenv("DEEPRESEARCH_PROXY", "http://127.0.0.1:8080")
    monkeypatch.setenv("DEEPRESEARCH_HEADLESS", "false")
    c = load_config()
    assert c.proxy == "http://127.0.0.1:8080"
    assert c.headless is False

def test_cli_override_wins():
    c = load_config(proxy="http://x", headless=False)
    assert c.proxy == "http://x"
    assert c.headless is False
