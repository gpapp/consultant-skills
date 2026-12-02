"""Build a deck from a parsed Markdown spec."""
from __future__ import annotations

import os
import tempfile
from pathlib import Path

from .declarative import render_declarative
from .layouts import LAYOUTS
from .parser import DeckSpec
from .template import Template, set_sections


class BuildError(ValueError):
    pass


def _footer_text(spec: DeckSpec) -> str:
    footer = spec.footer
    date = spec.date
    if footer and date and date not in footer:
        return f"{footer}  |  {date}"
    return footer or date


def _sections(spec: DeckSpec) -> list[tuple[str, int, int]]:
    groups: list[tuple[str, int, int]] = []
    for slide in spec.slides:
        name = slide.section or "Deck"
        if groups and groups[-1][0] == name:
            start, _ = groups[-1][1], groups[-1][2]
            groups[-1] = (name, start, slide.number)
        else:
            groups.append((name, slide.number, slide.number))
    return groups


def _guard(output: Path, template: Path) -> None:
    if output.resolve() == template.resolve():
        raise BuildError("refusing to overwrite the template")


def build(spec: DeckSpec, template_path: Path, output_path: Path) -> dict[str, object]:
    _guard(output_path, template_path)
    if not template_path.exists():
        raise BuildError(f"template not found: {template_path}")

    tpl = Template(template_path)
    prs = tpl.prs
    footer = _footer_text(spec)
    for slide in spec.slides:
        if slide.mode == "declarative":
            render_declarative(prs, slide, slide.number, footer)
            continue
        fn = LAYOUTS.get(slide.layout)
        if fn is None:
            raise BuildError(f"slide {slide.number}: unknown layout '{slide.layout}'")
        fn(prs, slide.data, slide.number, footer)

    sections = _sections(spec)
    set_sections(prs, sections)

    prs.core_properties.title = spec.title or spec.path.stem
    prs.core_properties.subject = spec.subtitle
    prs.core_properties.author = str(spec.deck.get("author", "")).strip() or "pptx-builder"
    prs.core_properties.comments = "Built from Markdown with pptx-builder."

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix="pptx-build-", suffix=".pptx",
                                    dir=str(output_path.parent))
    os.close(fd)
    tmp = Path(tmp_name)
    try:
        prs.save(tmp)
        os.replace(tmp, output_path)
    finally:
        tpl.close()
        if tmp.exists():
            try:
                tmp.unlink()
            except OSError:
                pass

    return {
        "slides": len(spec.slides),
        "sections": len(sections),
        "output": output_path,
        "template": template_path,
        "footer": footer,
    }
