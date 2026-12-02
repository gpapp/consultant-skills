"""Parse the Markdown + YAML deck description."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

HEADING = re.compile(r"^##\s+Slide\s+(\d+)\s*[—–-]\s*(.+?)\s*$", re.IGNORECASE)
FENCE_START = re.compile(r"^(```|~~~)\s*ya?ml\s*$", re.IGNORECASE)


class DeckError(ValueError):
    pass


@dataclass
class SlideSpec:
    number: int
    heading: str
    data: dict[str, Any]
    source_line: int

    @property
    def layout(self) -> str:
        return str(self.data.get("layout", "")).strip()

    @property
    def base(self) -> str:
        return str(self.data.get("base", "")).strip()

    @property
    def mode(self) -> str:
        """'legacy' for named layouts, 'declarative' for base + elements."""
        return "declarative" if self.base else "legacy"

    @property
    def section(self) -> str:
        return str(self.data.get("section", "")).strip()

    @property
    def title(self) -> str:
        return str(self.data.get("title", self.heading)).strip()


@dataclass
class DeckSpec:
    path: Path
    meta: dict[str, Any]
    slides: list[SlideSpec] = field(default_factory=list)

    @property
    def deck(self) -> dict[str, Any]:
        return dict(self.meta.get("deck", {}))

    @property
    def title(self) -> str:
        return str(self.deck.get("title", "")).strip()

    @property
    def subtitle(self) -> str:
        return str(self.deck.get("subtitle", "")).strip()

    @property
    def date(self) -> str:
        return str(self.deck.get("date", "")).strip()

    @property
    def footer(self) -> str:
        return str(self.deck.get("footer", "")).strip()

    @property
    def output(self) -> str:
        return str(self.meta.get("output", "")).strip()

    @property
    def template(self) -> str:
        return str(self.meta.get("template", "")).strip()


def _read_front_matter(text: str) -> tuple[dict[str, Any], str, int]:
    lines = text.splitlines()
    start = 0
    while start < len(lines) and not lines[start].strip():
        start += 1
    if start >= len(lines) or lines[start].strip() != "---":
        return {}, text, 0
    end = None
    for i in range(start + 1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        raise DeckError("front matter starts with --- but has no closing ---")
    raw = "\n".join(lines[start + 1 : end])
    try:
        meta = yaml.safe_load(raw) or {}
    except yaml.YAMLError as exc:
        raise DeckError(f"front matter is not valid YAML: {exc}") from exc
    if not isinstance(meta, dict):
        raise DeckError("front matter must be a YAML mapping")
    body = "\n".join(lines[end + 1 :])
    return meta, body, end + 1


def _extract_yaml_block(lines: list[str], start: int) -> tuple[dict[str, Any], int]:
    i = start
    while i < len(lines) and not lines[i].strip():
        i += 1
    if i >= len(lines):
        raise DeckError("slide has no YAML block")
    m = FENCE_START.match(lines[i].strip())
    if not m:
        raise DeckError(f"slide must start with a ```yaml block, found: {lines[i].strip()[:80]}")
    fence = m.group(1)
    i += 1
    block: list[str] = []
    while i < len(lines):
        if lines[i].strip() == fence:
            break
        block.append(lines[i])
        i += 1
    else:
        raise DeckError("YAML block is not closed")
    try:
        data = yaml.safe_load("\n".join(block)) or {}
    except yaml.YAMLError as exc:
        raise DeckError(f"slide YAML is invalid: {exc}") from exc
    if not isinstance(data, dict):
        raise DeckError("slide YAML must be a mapping")
    return data, i + 1


def load_deck(path: Path) -> DeckSpec:
    text = path.read_text(encoding="utf-8-sig")
    meta, body, body_start = _read_front_matter(text)
    lines = body.splitlines()
    headings: list[tuple[int, int, str]] = []
    for i, line in enumerate(lines):
        m = HEADING.match(line.strip())
        if m:
            headings.append((i, int(m.group(1)), m.group(2).strip()))
    if not headings:
        raise DeckError("no slides found; use headings like '## Slide 1 — Cover'")

    spec = DeckSpec(path=path, meta=meta)
    for idx, (line_no, number, heading) in enumerate(headings):
        next_line = headings[idx + 1][0] if idx + 1 < len(headings) else len(lines)
        block_lines = lines[line_no + 1 : next_line]
        data, _ = _extract_yaml_block(block_lines, 0)
        has_layout = bool(str(data.get("layout", "")).strip())
        has_base = bool(str(data.get("base", "")).strip())
        if has_layout == has_base:
            raise DeckError(
                f"slide {number} ({heading}) must have exactly one of layout: or base:"
            )
        spec.slides.append(
            SlideSpec(
                number=number,
                heading=heading,
                data=data,
                source_line=body_start + line_no + 1,
            )
        )

    numbers = [s.number for s in spec.slides]
    expected = list(range(1, len(numbers) + 1))
    if numbers != expected:
        raise DeckError(f"slide numbers must run 1..{len(numbers)} in order; found {numbers}")
    return spec
