import os
import subprocess
import sys
from pathlib import Path

import pytest


@pytest.mark.network
def test_dr_research_smoke(tmp_path):
    """Run the real `dr research` CLI end-to-end and ensure a report file is written."""
    out = tmp_path / "smoke-report.md"
    env = os.environ.copy()
    env.setdefault("DEEPRESEARCH_MIN_DELAY", "0")
    env.setdefault("DEEPRESEARCH_HEADLESS", "true")
    env.setdefault("DEEPRESEARCH_MAX_QUERIES", "1")

    project_root = Path(__file__).resolve().parents[1]
    cmd = [
        sys.executable,
        "-m",
        "deepresearch",
        "research",
        "python",
        "--max-queries",
        "1",
        "--depth",
        "0",
        "--out",
        str(out),
    ]
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=300,
        env=env,
        cwd=str(project_root),
    )
    assert result.returncode == 0, (
        f"dr research failed (rc={result.returncode})\n"
        f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
    )
    assert out.exists(), "report file was not created"
    assert out.stat().st_size > 0, "report file is empty"
    text = out.read_text(encoding="utf-8")
    assert "# Deep Research" in text