from typer.testing import CliRunner
from deepresearch.cli import app


def test_help():
    r = CliRunner().invoke(app, ["--help"])
    assert r.exit_code == 0
    assert "research" in r.output
    assert "doctor" in r.output
    assert "session" in r.output


def test_no_proxy_or_headless_options():
    r = CliRunner().invoke(app, ["research", "--help"])
    assert r.exit_code == 0
    assert "--proxy" not in r.output
    assert "--headless" not in r.output


def test_research_forwards_only_provided_options(monkeypatch):
    from unittest.mock import patch
    from typer.testing import CliRunner
    from deepresearch.cli import app

    calls = {}

    def fake_load_config(**kw):
        calls["kw"] = kw
        from deepresearch.config import Config
        return Config()

    async def fake_research(cfg, topic):
        return "r"

    def fake_write(report, path):
        from pathlib import Path
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(str(report))

    monkeypatch.setenv("DEEPRESEARCH_PROXY", "http://env:1")
    monkeypatch.setenv("DEEPRESEARCH_HEADLESS", "false")
    with patch("deepresearch.cli.load_config", fake_load_config), \
         patch("deepresearch.cli.run_research", fake_research), \
         patch("deepresearch.cli.write_report", fake_write):
        r = CliRunner().invoke(app, ["research", "topic", "--depth", "2", "--max-queries", "5", "--model", "foo"])
    assert r.exit_code == 0, r.output
    assert calls["kw"] == {"depth": 2, "max_queries": 5, "model": "foo"}, calls["kw"]

    calls2 = {}

    def fake_load_config2(**kw):
        calls2["kw"] = kw
        from deepresearch.config import Config
        return Config()

    with patch("deepresearch.cli.load_config", fake_load_config2), \
         patch("deepresearch.cli.run_research", fake_research), \
         patch("deepresearch.cli.write_report", fake_write):
        r2 = CliRunner().invoke(app, ["research", "topic"])
    assert r2.exit_code == 0, r2.output
    assert calls2["kw"] == {}, calls2["kw"]


def test_research_out_honoured(monkeypatch, tmp_path):
    from unittest.mock import patch
    from typer.testing import CliRunner
    from deepresearch.cli import app

    out_file = tmp_path / "out.md"

    def fake_load_config(**kw):
        from deepresearch.config import Config
        c = Config()
        c.output_dir = tmp_path
        return c

    async def fake_research(cfg, topic):
        return "r"

    paths = []

    def fake_write(report, path):
        from pathlib import Path
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(str(report))
        paths.append(p)

    with patch("deepresearch.cli.load_config", fake_load_config), \
         patch("deepresearch.cli.run_research", fake_research), \
         patch("deepresearch.cli.write_report", fake_write):
        r = CliRunner().invoke(app, ["research", "topic", "--out", str(out_file)])
    assert r.exit_code == 0, r.output
    assert paths and paths[0] == out_file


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

    async def fake_research(cfg, topic):
        return "r"

    def fake_write(report, path):
        from pathlib import Path
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(str(report))
        paths.append(p)

    with patch("deepresearch.cli.load_config", fake_load_config), \
         patch("deepresearch.cli.run_research", fake_research), \
         patch("deepresearch.cli.write_report", fake_write):
        r1 = CliRunner().invoke(app, ["research", "topic"])
        r2 = CliRunner().invoke(app, ["research", "topic"])
    assert r1.exit_code == 0 and r2.exit_code == 0
    assert len(paths) == 2
    assert paths[0] != paths[1]
    assert paths[0].name.startswith("topic-")


def test_research_failure_sets_nonzero_exit_and_message(monkeypatch, tmp_path):
    from unittest.mock import patch
    from typer.testing import CliRunner
    from deepresearch.cli import app

    class FakeReport:
        blocked = False
        failed = True
        errors = ["boom"]
        limits = ["Error on query 'topic': boom"]

    def fake_load_config(**kw):
        from deepresearch.config import Config
        c = Config()
        c.output_dir = tmp_path
        return c

    async def fake_research(cfg, topic):
        return FakeReport()

    def fake_write(report, path):
        from pathlib import Path
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("report")

    with patch("deepresearch.cli.load_config", fake_load_config), \
         patch("deepresearch.cli.run_research", fake_research), \
         patch("deepresearch.cli.write_report", fake_write):
        r = CliRunner().invoke(app, ["research", "topic"])
    assert r.exit_code == 1
    assert "DEEPRESEARCH_PROXY is no longer relevant" in r.output
    assert "API key" in r.output or "api key" in r.output.lower()
    assert "model" in r.output.lower()
    assert "quota" in r.output.lower()


def test_doctor_registered():
    r = CliRunner().invoke(app, ["--help"])
    assert r.exit_code == 0
    assert "doctor" in r.output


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


def test_doctor_exits_nonzero_on_failure():
    from unittest.mock import patch
    from typer.testing import CliRunner
    from deepresearch.cli import app

    async def fake_run_doctor(cfg):
        return [{"name": "x", "ok": False, "detail": "bad"}]

    with patch("deepresearch.doctor.run_doctor", fake_run_doctor):
        r = CliRunner().invoke(app, ["doctor"])
    assert r.exit_code == 1
    assert "[FAIL] x: bad" in r.output