"""Command line entry point for the deck compiler."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .builder import BuildError, build
from .parser import DeckError, load_deck
from .render import render
from .sync import SyncError, patch, write_manifest
from .validate import validate


def _find_workspace_root(start: Path) -> Path | None:
    for parent in [start, *start.parents]:
        if (parent / "10 Templates").is_dir():
            return parent
    return None


def _resolve(source: Path, value: str, default: str | None = None) -> Path:
    raw = value or default or ""
    path = Path(raw)
    if not path.is_absolute():
        path = source.parent / path
    return path.resolve()


def _resolve_template(source: Path, value: str) -> Path:
    raw = (value or "").strip()
    if not raw:
        raise BuildError("template is required (set front matter template: or pass --template)")
    candidate = Path(raw)
    if candidate.is_absolute():
        return candidate.resolve()
    local = (source.parent / candidate).resolve()
    if local.exists():
        return local
    root = _find_workspace_root(source.parent)
    if root is not None:
        from_templates = (root / "10 Templates" / candidate.name).resolve()
        if from_templates.exists():
            return from_templates
        by_name = (root / "10 Templates" / raw).resolve()
        if by_name.exists():
            return by_name
    return local


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build a deck from Markdown.")
    parser.add_argument("--source", default="deck.md", help="Markdown deck description")
    parser.add_argument("--template", help="Template .potx/.pptx path or filename from 10 Templates (overrides front matter)")
    parser.add_argument("--output", help="Output .pptx path (overrides front matter)")
    parser.add_argument("--check", action="store_true", help="Validate only")
    parser.add_argument("--build", action="store_true", help="Build the deck")
    parser.add_argument("--patch", action="store_true",
                        help="Sync Markdown into an existing deck, changing only changed slides")
    parser.add_argument("--render", action="store_true", help="Build, render PNGs and a contact sheet")
    parser.add_argument("--dpi", type=int, default=150, help="PNG resolution for --render")
    args = parser.parse_args(argv)

    source = Path(args.source).resolve()
    if not source.exists():
        print(f"error: source not found: {source}", file=sys.stderr)
        return 2
    try:
        spec = load_deck(source)
    except DeckError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    errors, warnings = validate(spec)
    for warning in warnings:
        print(f"warning: {warning}")
    if errors:
        for error in errors:
            print(f"error: {error}", file=sys.stderr)
        return 2
    print(f"Check OK: {len(spec.slides)} slides")

    if not (args.build or args.patch or args.render):
        return 0

    try:
        template_path = _resolve_template(source, args.template or spec.template)
    except BuildError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if not template_path.exists():
        print(f"error: template not found: {template_path}", file=sys.stderr)
        return 2
    default_output = f"output/{spec.title or spec.path.stem}.pptx"
    output_path = _resolve(source, args.output or spec.output, default_output)

    try:
        if args.patch:
            info = patch(spec, template_path, output_path)
            print(f"Patched {info['slides']} slides "
                  f"({info['reused']} unchanged, {info['created']} new, "
                  f"{info['deleted']} removed)")
            if info["metadata_changed"]:
                print("Deck metadata updated")
            print(f"Manifest: {info['manifest']}")
        else:
            info = build(spec, template_path, output_path)
            print(f"Built {info['slides']} slides, {info['sections']} sections")
            manifest = write_manifest(output_path, spec, template_path)
            print(f"Manifest: {manifest}")
        print(f"Template: {template_path}")
        print(f"Output:   {output_path}")
    except (BuildError, SyncError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.render:
        try:
            sheet = render(output_path,
                           output_path.parent / "render" / output_path.stem,
                           args.dpi)
        except Exception as exc:
            print(f"error: render failed: {exc}", file=sys.stderr)
            return 2
        print(f"Contact sheet: {sheet}")
    return 0
