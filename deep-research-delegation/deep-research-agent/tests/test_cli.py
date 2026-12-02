from typer.testing import CliRunner
from deepresearch.cli import app


def test_help():
    r = CliRunner().invoke(app, ["--help"])
    assert r.exit_code == 0
    assert "research" in r.output
    assert "doctor" in r.output

def test_research_forwards_only_provided_options(monkeypatch):
    from unittest.mock import patch
    from typer.testing import CliRunner
    from deepresearch.cli import app

    calls = {}

    def fake_load_config(**kw):
        calls["kw"] = kw
        from deepresearch.config import Config
        return Config()

    class FakeSession:
        def __init__(self, cfg):
            self.cfg = cfg

        async def __aenter__(self):
            return self

        async def __aexit__(self, *a):
            return None

    async def fake_research(cfg, topic, session=None):
        return "r"

    def fake_write(report, path):
        from pathlib import Path
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(str(report))

    monkeypatch.setenv("DEEPRESEARCH_PROXY", "http://env:1")
    monkeypatch.setenv("DEEPRESEARCH_HEADLESS", "false")
    with patch("deepresearch.cli.load_config", fake_load_config), \
         patch("deepresearch.cli.BrowserSession", FakeSession), \
         patch("deepresearch.cli.run_research", fake_research), \
         patch("deepresearch.cli.write_report", fake_write):
        r = CliRunner().invoke(app, ["research", "topic"])
    assert r.exit_code == 0, r.output
    assert calls["kw"] == {}, calls["kw"]


def test_doctor_uses_patched_run_doctor():
    from unittest.mock import patch
    from typer.testing import CliRunner
    from deepresearch.cli import app

    async def fake_run_doctor(cfg):
        return [{"name": "x", "ok": True, "detail": "d"}]

    with patch("deepresearch.doctor.run_doctor", fake_run_doctor):
        r = CliRunner().invoke(app, ["doctor"])
    assert r.exit_code == 0
    assert "[OK] x: d" in r.output


def test_research_default_out_unique(monkeypatch, tmp_path):
    from unittest.mock import patch
    from typer.testing import CliRunner
    from deepresearch.cli import app

    paths = []

    def fake_load_config(**kw):
        from deepresearch.config import Config
        c = Config()
        c.output_dir = tmp_path
        return c

    class FakeSession:
        def __init__(self, cfg):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *a):
            return None

    async def fake_research(cfg, topic, session=None):
        return "r"

    def fake_write(report, path):
        from pathlib import Path
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(str(report))
        paths.append(p)

    with patch("deepresearch.cli.load_config", fake_load_config), \
         patch("deepresearch.cli.BrowserSession", FakeSession), \
         patch("deepresearch.cli.run_research", fake_research), \
         patch("deepresearch.cli.write_report", fake_write):
        r1 = CliRunner().invoke(app, ["research", "topic"])
        r2 = CliRunner().invoke(app, ["research", "topic"])
    assert r1.exit_code == 0 and r2.exit_code == 0
    assert len(paths) == 2
    assert paths[0] != paths[1]
    assert paths[0].name.startswith("topic-")
