import os
from pathlib import Path

from deepresearch.config import Config, load_config, _load_dotenv


def test_defaults(monkeypatch, tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.chdir(tmp_path)
    for name in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "GOOGLE_GENAI_API_KEY"):
        monkeypatch.delenv(name, raising=False)
    c = load_config()
    assert c.api_key is None
    assert c.model == "gemini-3.5-flash-lite"
    assert c.min_delay_s == 5.0
    assert c.max_queries == 20
    assert c.depth == 2
    assert c.output_dir == Path("reports")


def test_legacy_fields_absent():
    c = Config()
    for f in ("proxy", "locale", "hl", "gl", "headless", "fetch_sources"):
        assert not hasattr(c, f)


def test_env_key_wins(monkeypatch, tmp_path):
    (tmp_path / ".env").write_text("GEMINI_API_KEY=fromfile\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("GEMINI_API_KEY", "fromenv")
    c = load_config()
    assert c.api_key == "fromenv"


def test_dotenv_project_supplies_key(monkeypatch, tmp_path):
    (tmp_path / ".env").write_text("GEMINI_API_KEY=secret123\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_GENAI_API_KEY", raising=False)
    c = load_config()
    assert c.api_key == "secret123"


def test_global_secret_file(monkeypatch, tmp_path):
    home = tmp_path / "home"
    (home / ".secrets").mkdir(parents=True)
    (home / ".secrets" / "gemini-key").write_text("globalkey\n", encoding="utf-8")
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_GENAI_API_KEY", raising=False)
    c = load_config()
    assert c.api_key == "globalkey"


def test_no_key(monkeypatch, tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.chdir(tmp_path)
    for name in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "GOOGLE_GENAI_API_KEY"):
        monkeypatch.delenv(name, raising=False)
    c = load_config()
    assert c.api_key is None


def test_model_default_and_override(monkeypatch):
    monkeypatch.delenv("DEEPRESEARCH_MODEL", raising=False)
    assert load_config().model == "gemini-3.5-flash-lite"
    monkeypatch.setenv("DEEPRESEARCH_MODEL", "bar")
    assert load_config().model == "bar"
    assert load_config(model="foo").model == "foo"


def test_load_dotenv(tmp_path):
    p = tmp_path / ".env"
    p.write_text("A=1\n# comment\nB=two words\nC=\"quoted\"\n", encoding="utf-8")
    assert _load_dotenv(p) == {"A": "1", "B": "two words", "C": "quoted"}
    assert _load_dotenv(tmp_path) == {"A": "1", "B": "two words", "C": "quoted"}


def test_secret_env_name_order(monkeypatch, tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setenv("GOOGLE_API_KEY", "googlekey")
    for name in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "GOOGLE_GENAI_API_KEY"):
        pass
    c = load_config()
    assert c.api_key == "googlekey"


def test_workspace_root_dotenv(monkeypatch, tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    (tmp_path / ".env").write_text("GEMINI_API_KEY=workspacekey\n", encoding="utf-8")
    monkeypatch.chdir(project)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_GENAI_API_KEY", raising=False)
    # fixed project root is actual repo; cwd parent is tmp_path. Ensure no project .env
    c = load_config()
    assert c.api_key == "workspacekey"