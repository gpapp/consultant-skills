"""Compile a declarative slide: a real template base plus ordered primitives.

A declarative slide does not reuse a copied slide.  It starts on one of the
template's own master variations (``base:``) and places named primitives
(``elements:``) at explicit positions using palette tokens.  The element
renderer lives in :mod:`pptx_builder.elements`.
"""
from __future__ import annotations

import math
from typing import Any

from . import bases, elements
from .primitives import add_notes, add_para, set_footer, textbox
from .theme import (
    BRIGHT_BLUE,
    DEEP_BLUE,
    LEFT,
    MID_BLUE,
    WHITE,
)

# Geometry anchors available to declarative geometry fields.  Values may be
# written as ANCHOR names, inches, px or plain numbers (inches).
_STATIC_ANCHORS = {
    "LEFT": 0.48,
    "RIGHT": 12.85,
    "CENTER_X": 6.665,
    "CONTENT_WIDTH": 12.37,
    "BODY_BOTTOM": 6.34,
    "CONTENT_BOTTOM": 6.78,
    "TITLE_TOP": 0.48,
    "TITLE_HEIGHT": 0.51,
    "KICKER_Y": 6.36,
    "KICKER_HEIGHT": 0.46,
}

_GEOMETRY_KEYS = (
    "x", "y", "w", "h", "posX", "posY", "posx", "posy",
    "width", "height", "left", "top",
)


def _anchors(body_top: float) -> dict[str, float]:
    out = dict(_STATIC_ANCHORS)
    out["BODY_TOP"] = body_top
    out["BODY_START"] = body_top
    out["BODY_HEIGHT"] = max(0.0, 6.34 - body_top)
    return out


def _resolve_value(value: Any, anchors: dict[str, float]) -> Any:
    if isinstance(value, str):
        key = value.strip().upper()
        if key in anchors:
            return anchors[key]
    return value


def _resolve_element(element: dict[str, Any], anchors: dict[str, float]) -> dict[str, Any]:
    """Replace named geometry anchors with inches before geometry parsing."""
    out = dict(element)
    for key in _GEOMETRY_KEYS:
        if key in out:
            out[key] = _resolve_value(out[key], anchors)
    if isinstance(out.get("box"), (list, tuple)):
        out["box"] = [_resolve_value(v, anchors) for v in out["box"]]
    return out


def _fill_placeholder(slide, idx: int, text: str, size: float) -> None:
    for ph in slide.placeholders:
        if ph.placeholder_format.idx == idx:
            tf = ph.text_frame
            tf.clear()
            add_para(tf, str(text), size, False, WHITE, first=True, line_spacing=1.1)
            return


def _title_placeholder(slide, text: str, size: float = 40) -> None:
    title = slide.shapes.title
    tf = title.text_frame
    tf.clear()
    add_para(tf, str(text), size, True, WHITE, first=True, line_spacing=0.95)


def _cover(slide, data: dict[str, Any], footer: str) -> None:
    _title_placeholder(slide, data.get("title", ""), 40)
    _fill_placeholder(slide, 10, data.get("subtitle", ""), 18)
    _fill_placeholder(slide, 13, data.get("footer", footer) or footer, 10)


def _chapter(slide, data: dict[str, Any]) -> None:
    _title_placeholder(slide, data.get("title", ""), 40)


def _content(slide, data: dict[str, Any], dark: bool) -> float:
    # Fill the template's real title placeholder rather than drawing a new
    # textbox on top of it. Replacing only the run text keeps the master's
    # font family, size and colour intact.
    title_ph = slide.shapes.title
    if title_ph is not None:
        tf = title_ph.text_frame
        if tf.paragraphs and tf.paragraphs[0].runs:
            tf.paragraphs[0].runs[0].text = str(data.get("title", ""))
            for p in tf.paragraphs[1:]:
                p.text = ""
        else:
            tf.text = str(data.get("title", ""))
    muted = BRIGHT_BLUE if dark else MID_BLUE
    subtitle = str(data.get("subtitle", "")).strip()
    if not subtitle:
        return 1.55
    lines = min(2, max(1, math.ceil(len(subtitle) / 112)))
    textbox(slide, 0.48, 1.08, 12.37, 0.30 if lines == 1 else 0.56,
            subtitle, 14, False, muted, line_spacing=1.12)
    return 1.55 + (lines - 1) * 0.31


def render_declarative(prs, spec, number: int, footer: str):
    """Draw one declarative slide and return it."""
    data = spec.data
    base_name = getattr(spec, "base", "") or data.get("base", "title_only")
    slide, base = bases.new_slide(prs, base_name)

    if base.alias.startswith("cover"):
        _cover(slide, data, footer)
        body_top = 2.40
    elif base.alias.startswith("chapter"):
        _chapter(slide, data)
        body_top = 2.40
    else:
        body_top = _content(slide, data, base.dark)

    anchors = _anchors(body_top)
    ctx = {
        "body_top": body_top,
        "body_bottom": anchors["BODY_BOTTOM"],
        "dark": base.dark,
        "base": base.alias,
        "anchors": anchors,
    }
    for element in data.get("elements") or []:
        if not isinstance(element, dict):
            raise ValueError(f"slide {number}: each element must be a mapping")
        elements.render_element(slide, _resolve_element(element, anchors), ctx)

    set_footer(slide, number, footer)
    add_notes(slide, str(data.get("notes", "")))
    return slide
