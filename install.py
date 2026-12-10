#!/usr/bin/env python3
"""Install the consultant skills pack into OpenCode and/or Claude Code.

Cross-platform: Windows, macOS and Linux. Standard library only, so it runs with
any Python 3.8+ interpreter without a virtual environment.

Usage:
    python3 install.py                     # install into every harness found
    python3 install.py --harness opencode
    python3 install.py --harness claude
    python3 install.py --pull              # git pull --ff-only first
    python3 install.py --dry-run

Personal install locations:
    OpenCode    ~/.config/opencode/skills/<id>/ , ~/.config/opencode/agents/<id>.md
    Claude Code ~/.claude/skills/<id>/          , ~/.claude/agents/<id>.md

Existing skills and agents from other sources are left untouched. Only folders
and files whose names this pack owns are replaced.
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HOME = Path.home()
REPO = Path(__file__).resolve().parent

TARGETS = {
    "opencode": {
        "skills": HOME / ".config" / "opencode" / "skills",
        "agents": HOME / ".config" / "opencode" / "agents",
        "agent_style": "opencode",
    },
    "claude": {
        "skills": HOME / ".claude" / "skills",
        "agents": HOME / ".claude" / "agents",
        "agent_style": "claude",
    },
}

IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store", ".git")


def split_front_matter(text):
    """Return (front_matter_lines, body). Empty front matter if absent."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return [], lines
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return lines[1:i], lines[i + 1:]
    return [], lines


def claude_agent_text(text, stem):
    """Convert an OpenCode agent file to Claude Code subagent front matter."""
    fm, body = split_front_matter(text)
    out = []
    skipping_indent = False
    has_name = False
    has_tools = False
    for line in fm:
        indented = line.startswith((" ", "\t"))
        if skipping_indent and indented:
            continue
        skipping_indent = False
        if line.startswith("mode:"):
            continue
        if line.startswith("permission") or line.startswith("permissions"):
            skipping_indent = True
            continue
        if line.startswith("name:"):
            has_name = True
        if line.startswith("tools:"):
            has_tools = True
        out.append(line)
    if not has_name:
        out.insert(0, "name: %s" % stem)
    if not has_tools:
        if stem == "processing-raw-intake":
            out.append("tools: Read, Write, Edit, Bash, Glob, Grep, Skill")
        else:
            out.append("tools: WebSearch, WebFetch")
    return "---\n" + "\n".join(out) + "\n---\n" + "\n".join(body).rstrip() + "\n"


def install_skills(harness, spec, dry_run):
    src_root = REPO / "skills"
    if not src_root.is_dir():
        print("  no skills/ folder in %s" % REPO)
        return 0
    dest_root = spec["skills"]
    if not dry_run:
        dest_root.mkdir(parents=True, exist_ok=True)
    installed = []
    for src in sorted(p for p in src_root.iterdir() if p.is_dir()):
        if not (src / "SKILL.md").is_file():
            continue
        dest = dest_root / src.name
        if dry_run:
            print("  would install skill  %s -> %s" % (src.name, dest))
        else:
            if dest.exists():
                shutil.rmtree(dest)
            shutil.copytree(src, dest, ignore=IGNORE)
            print("  skill  %s" % src.name)
        installed.append(src.name)
    return len(installed)


def install_agents(harness, spec, dry_run):
    src_root = REPO / "agents"
    if not src_root.is_dir():
        return 0
    dest_root = spec["agents"]
    if not dry_run:
        dest_root.mkdir(parents=True, exist_ok=True)
    installed = []
    for src in sorted(src_root.glob("*.md")):
        dest = dest_root / src.name
        text = src.read_text(encoding="utf-8")
        if spec["agent_style"] == "claude":
            text = claude_agent_text(text, src.stem)
        if dry_run:
            print("  would install agent  %s -> %s" % (src.name, dest))
        else:
            dest.write_text(text, encoding="utf-8", newline="\n")
            print("  agent  %s" % src.name)
        installed.append(src.name)
    return len(installed)


def report_environment():
    """Print the platform requirements and what is present on this machine."""
    import platform

    print("\nPlatform requirements")
    print("  Python          %s (requires 3.8+)" % platform.python_version())

    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice and sys.platform == "darwin":
        mac_path = "/Applications/LibreOffice.app/Contents/MacOS/soffice"
        if os.path.exists(mac_path):
            soffice = mac_path
    pdftoppm = shutil.which("pdftoppm")

    for label, found, note in (
        ("LibreOffice", soffice, "needed only for --render"),
        ("Poppler", pdftoppm, "needed only for --render"),
    ):
        state = "found" if found else "not found"
        print("  %-15s %s (%s)" % (label, state, note))

    print("  Glyph icons     Windows only; SVG icons work on every platform")
    print("  Deck builds     --check and --build need only Python and the template")


def main():
    parser = argparse.ArgumentParser(description="Install consultant skills and agents.")
    parser.add_argument(
        "--harness",
        choices=["opencode", "claude", "all"],
        default="all",
        help="target harness (default: all)",
    )
    parser.add_argument("--pull", action="store_true", help="git pull --ff-only first")
    parser.add_argument("--dry-run", action="store_true", help="show what would change")
    args = parser.parse_args()

    if args.pull:
        print("Pulling %s" % REPO)
        result = subprocess.run(["git", "-C", str(REPO), "pull", "--ff-only"])
        if result.returncode != 0:
            print("git pull failed; continuing with the local checkout", file=sys.stderr)

    harnesses = ["opencode", "claude"] if args.harness == "all" else [args.harness]
    total_skills = total_agents = 0
    for name in harnesses:
        spec = TARGETS[name]
        print("\n%s" % name)
        total_skills += install_skills(name, spec, args.dry_run)
        total_agents += install_agents(name, spec, args.dry_run)

    print(
        "\n%s %d skill(s) and %d agent(s) across %s."
        % ("Would install" if args.dry_run else "Installed",
           total_skills, total_agents, ", ".join(harnesses))
    )
    print("Restart the harness to pick up changes.")
    report_environment()
    return 0


if __name__ == "__main__":
    sys.exit(main())
