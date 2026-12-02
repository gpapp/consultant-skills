"""Declarative primitive registry.

A declarative slide is a list of elements placed on a template base.  Each
element names a primitive, a geometry box and palette-token colours.  The
primitives here are compositions of the low-level shapes in ``primitives.py``;
none of them copies a slide from the template or from an existing deck.
"""
from __future__ import annotations

import math
from typing import Any

from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

from .geometry import box
from .icons import DEFAULT_FAMILY
from .palette import color
from .primitives import (
    add_para,
    arrow,
    card,
    chevron,
    chip,
    circle_number,
    footnote,
    icon,
    kicker,
    rounded,
    textbox,
)
from .theme import (
    BLACK,
    BRIGHT_BLUE,
    DEEP_BLUE,
    GREY,
    ICE_BLUE,
    LIGHT_BLUE,
    MID_BLUE,
    ORANGE,
    WHITE,
)


def _c(value: Any, default: RGBColor) -> RGBColor:
    """Resolve a palette token, falling back to a theme colour."""
    return color(value, default)


def _icon_opts(el: dict[str, Any], item: dict[str, Any] | None = None) -> dict[str, Any]:
    """Icon mechanism overrides shared by single cards and card grids."""
    merged: dict[str, Any] = {**el, **(item or {})}
    graphic = str(merged.get("graphic", merged.get("icon_graphic", ""))).strip().lower() or None
    family = str(merged.get("family", merged.get("font", DEFAULT_FAMILY))).strip().lower()
    plate = str(merged.get("plate", "rounded")).strip().lower()
    return {"icon_graphic": graphic, "icon_family": family, "icon_plate": plate}


def _text(slide, el: dict[str, Any]) -> None:
    x, y, w, h = box(el)
    size = float(el.get("size", 14))
    textbox(
        slide, x, y, w, h, str(el.get("text", "")),
        size=size,
        bold=bool(el.get("bold", False)),
        color=_c(el.get("color"), DEEP_BLUE if el.get("bold") else BLACK),
        align=_align(el.get("align", "left")),
        anchor=_anchor(el.get("anchor", "top")),
        line_spacing=float(el.get("line_spacing", 1.1)),
        italic=bool(el.get("italic", False)),
    )


def _align(value: Any):
    name = str(value or "left").lower()
    return {
        "center": PP_ALIGN.CENTER, "middle": PP_ALIGN.CENTER,
        "right": PP_ALIGN.RIGHT, "left": PP_ALIGN.LEFT,
    }.get(name, PP_ALIGN.LEFT)


def _anchor(value: Any):
    name = str(value or "top").lower()
    return {
        "middle": MSO_ANCHOR.MIDDLE, "center": MSO_ANCHOR.MIDDLE,
        "bottom": MSO_ANCHOR.BOTTOM, "top": MSO_ANCHOR.TOP,
    }.get(name, MSO_ANCHOR.TOP)


def _card(slide, el: dict[str, Any]) -> None:
    x, y, w, h = box(el)
    items = el.get("cards") or [el]
    item = items[0] if items else {}
    card(
        slide, x, y, w, h,
        str(item.get("title", el.get("title", ""))),
        str(item.get("description", item.get("desc", el.get("description", el.get("desc", ""))))),
        fill=_c(el.get("fill"), ICE_BLUE),
        number=str(item.get("number", el.get("number", ""))) or None,
        number_fill=_c(el.get("badge_color"), DEEP_BLUE),
        title_color=_c(el.get("title_color"), DEEP_BLUE),
        valign=str(el.get("valign", "middle")),
        icon_name=str(item.get("icon", el.get("icon", ""))) or None,
        **_icon_opts(el, item),
    )


def _card_grid(slide, el: dict[str, Any]) -> None:
    x, y, w, h = box(el)
    items = el.get("cards") or []
    cols = max(1, int(el.get("cols", len(items) or 1)))
    rows = math.ceil(len(items) / cols) if items else 1
    gap = float(el.get("gap", 0.18))
    cw = (w - gap * (cols - 1)) / cols
    ch = (h - gap * (rows - 1)) / rows
    numbered = bool(el.get("numbered", False))
    for i, item in enumerate(items):
        cx = x + (i % cols) * (cw + gap)
        cy = y + (i // cols) * (ch + gap)
        fill = _c(item.get("fill") or el.get("fill"), LIGHT_BLUE if i % 2 else ICE_BLUE)
        card(
            slide, cx, cy, cw, ch,
            str(item.get("title", "")),
            str(item.get("description", item.get("desc", ""))),
            fill=fill,
            number=str(i + 1) if numbered else None,
            number_fill=_c(el.get("badge_color"), DEEP_BLUE),
            title_color=_c(el.get("title_color"), DEEP_BLUE),
            valign="middle",
            icon_name=str(item.get("icon", "")) or None,
            **_icon_opts(el, item),
        )


def _chevron_with_text(slide, el: dict[str, Any]) -> None:
    x, y, w, h = box(el)
    items = el.get("items") or []
    if not items:
        return
    n = len(items)
    gap = float(el.get("gap", 0.06))
    width = (w - gap * (n - 1)) / n
    chev_h = min(float(el.get("chevron_height", 0.52)), h * 0.55)
    chev_y = y + max(0.0, (h - chev_h - 0.36) / 2)
    label_size = 12 if n > 5 else 13
    sub_size = 9.5 if n > 5 else 10.5
    for i, item in enumerate(items):
        cx = x + i * (width + gap)
        label = str(item.get("label", item.get("text", "")))
        chevron(
            slide, cx, chev_y, width, chev_h, label,
            first=(i == 0), date=str(item.get("date", "")) or None,
            size=float(item.get("size", label_size)),
        )
        sub = str(item.get("sub", item.get("description", item.get("desc", ""))))
        if sub:
            sy = chev_y + chev_h + 0.03
            sh = max(0.30, y + h - sy)
            band = rounded(slide, cx, sy, width, sh, LIGHT_BLUE, inset=0.06)
            tf = band.text_frame
            tf.clear()
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            add_para(tf, sub, sub_size, False, BLACK, first=True,
                     align=PP_ALIGN.CENTER, line_spacing=1.0)


def _panel(slide, el: dict[str, Any]) -> None:
    panels = el.get("panels") or ([el] if el.get("items") is not None else [])
    if not panels:
        return
    x, y, w, h = box(el)
    n = len(panels)
    gap = float(el.get("gap", 0.18))
    pw = (w - gap * (n - 1)) / n
    for i, panel in enumerate(panels):
        px = x + i * (pw + gap)
        shape = rounded(slide, px, y, pw, h, _c(panel.get("fill"), ICE_BLUE if i % 2 == 0 else GREY))
        tf = shape.text_frame
        tf.clear()
        add_para(tf, str(panel.get("header", "")), 12, True, DEEP_BLUE,
                 first=True, space_after=6, line_spacing=1.0)
        note = str(panel.get("note", ""))
        if note:
            add_para(tf, note, 10, False, MID_BLUE, space_after=6, line_spacing=1.0)
        items = panel.get("items") or []
        numbered = bool(panel.get("numbered", False))
        ty = y + (0.86 if note else 0.58)
        avail = max(0.30, y + h - 0.12 - ty)
        text_w = pw - 0.70 if numbered else pw - 0.36

        # Estimate wrapped lines so the item block always fits inside the
        # panel.  Long lists get a smaller font rather than spilling past the
        # panel edge and colliding with the band below.
        prepared: list[tuple[str, str, int]] = []
        for item in items:
            if isinstance(item, dict):
                title = str(item.get("title", ""))
                desc = str(item.get("description", item.get("desc", "")))
            else:
                title, desc = "", str(item)
            # ~16 characters per inch at 9.5 pt; undercounting gives some
            # items a phantom extra line and bunches the following ones.
            lines = max(desc.count("\n") + 1,
                        math.ceil(len(desc) / max(14, int(text_w * 16.0))))
            if title:
                lines += 1
            prepared.append((title, desc, lines))
        total_lines = sum(p[2] for p in prepared) or 1
        line_h = min(0.30, avail / total_lines)
        item_gap = min(0.08, max(0.0, (avail - line_h * total_lines)
                                / max(1, len(prepared))))
        body_size = max(8.0, min(9.5, line_h / 0.0265))
        title_size = max(8.5, min(10.5, body_size + 1.0))

        for j, (title, desc, lines) in enumerate(prepared):
            if numbered:
                circle_number(slide, px + 0.18, ty + 0.02, str(j + 1),
                              _c(panel.get("badge_color"), DEEP_BLUE), 0.26, 10)
                text_x = px + 0.54
                bullet = ""
            else:
                text_x = px + 0.18
                bullet = "•  "
            if title:
                textbox(slide, text_x, ty, text_w, line_h,
                        title, title_size, True, DEEP_BLUE)
                textbox(slide, text_x, ty + line_h, text_w, line_h * (lines - 1),
                        desc, body_size, False, BLACK, line_spacing=1.0)
            else:
                textbox(slide, text_x, ty, text_w, line_h * lines,
                        bullet + desc, body_size, False, BLACK, line_spacing=1.0)
            ty += line_h * lines + item_gap


def _band(slide, el: dict[str, Any]) -> None:
    x, y, w, h = box(el)
    fill = _c(el.get("fill"), MID_BLUE)
    shape = rounded(slide, x, y, w, h, fill, inset=0.20)
    tf = shape.text_frame
    tf.clear()
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    add_para(tf, str(el.get("text", "")), float(el.get("size", 12)),
             True, _c(el.get("color"), WHITE), first=True,
             align=PP_ALIGN.CENTER, line_spacing=1.0)


def _kicker(slide, el: dict[str, Any], ctx: dict[str, Any]) -> None:
    text = str(el.get("text", ""))
    if not text:
        return
    # Kicker owns bottom alignment. A declarative kicker may omit geometry;
    # in that case use the standard bottom band instead of failing the build.
    try:
        rect = box(el)
    except ValueError:
        rect = (0.48, 6.36, 12.37, 0.46)
    if rect != (0.48, 6.36, 12.37, 0.46):
        x, y, w, h = rect
        shape = rounded(slide, x, y, w, h, _c(el.get("fill"), MID_BLUE), inset=0.20)
        tf = shape.text_frame
        tf.clear()
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        add_para(tf, text, 13.5, True, _c(el.get("color"), WHITE), first=True,
                 align=PP_ALIGN.CENTER)
        return
    kicker(slide, text)


def _chip(slide, el: dict[str, Any]) -> None:
    x, y, w, h = box(el)
    chip(slide, x, y, w, h, str(el.get("text", "")),
         _c(el.get("fill"), DEEP_BLUE), _c(el.get("color"), WHITE),
         float(el.get("size", 11.5)), bool(el.get("bold", True)))


def _icon(slide, el: dict[str, Any]) -> None:
    x, y, w, h = box(el)
    size = min(w, h)
    graphic = str(el.get("graphic", "")).strip().lower() or None
    family = str(el.get("family", el.get("font", DEFAULT_FAMILY))).strip().lower()
    plate = str(el.get("plate", "rounded")).strip().lower()
    icon(slide, x, y, size, str(el.get("name", el.get("icon", ""))) or None,
         _c(el.get("color"), MID_BLUE),
         backplate=_c(el.get("fill"), DEEP_BLUE),
         graphic=graphic, family=family, plate=plate)


def _arrow_el(slide, el: dict[str, Any]) -> None:
    x, y, w, h = box(el)
    arrow(slide, x, y, w, h)


def _footnote_el(slide, el: dict[str, Any]) -> None:
    footnote(slide, str(el.get("text", "")), bool(el.get("has_kicker", False)))


def _table(slide, el: dict[str, Any]) -> None:
    x, y, w, h = box(el)
    columns = [str(c) for c in el.get("columns", [])]
    rows = el.get("rows") or []
    if not columns:
        return
    rel = el.get("widths") or [1] * len(columns)
    total = sum(float(v) for v in rel)
    widths = [float(v) * w / total for v in rel]
    header_h = float(el.get("header_height", 0.40))
    row_h = float(el.get("row_height", 0.54))
    rounded(slide, x, y, w, header_h, _c(el.get("header_fill"), DEEP_BLUE), inset=0.12)
    for i, col in enumerate(columns):
        cx = x + sum(widths[:i])
        textbox(slide, cx + 0.14, y + 0.08, widths[i] - 0.28, 0.26, col,
                10.5, True, WHITE)
    bar = el.get("bar") or {}
    highlight = {str(v) for v in el.get("highlight", [])}
    for r, row in enumerate(rows):
        ry = y + header_h + r * row_h
        is_high = str(row[0]) in highlight
        fill = LIGHT_BLUE if is_high else (GREY if r % 2 else ICE_BLUE)
        rounded(slide, x, ry + 0.03, w, row_h - 0.06, fill, inset=0.12)
        for i, cell in enumerate(row):
            cx = x + sum(widths[:i])
            if bar and i == int(bar.get("column", 2)):
                max_v = float(bar.get("max", 5))
                val = float(cell)
                track_x = cx + 0.16
                track_w = widths[i] - 1.18
                rounded(slide, track_x, ry + 0.21, track_w, 0.12, WHITE,
                        radius_pt=6, inset=0)
                rounded(slide, track_x, ry + 0.21,
                        track_w * min(1.0, val / max_v), 0.12,
                        _c(bar.get("color"), ORANGE if is_high else DEEP_BLUE),
                        radius_pt=6, inset=0)
                textbox(slide, cx + widths[i] - 0.86, ry + 0.10, 0.66, 0.30,
                        f"{val:g}", 11, True,
                        _c(bar.get("color"), ORANGE if is_high else DEEP_BLUE),
                        align=PP_ALIGN.RIGHT)
            else:
                textbox(slide, cx + 0.14, ry + 0.10, widths[i] - 0.28,
                        row_h - 0.16, str(cell), 11, is_high, BLACK,
                        line_spacing=1.0)


ELEMENTS = {
    "text": lambda s, e, c: _text(s, e),
    "textbox": lambda s, e, c: _text(s, e),
    "card": lambda s, e, c: _card(s, e),
    "card_grid": lambda s, e, c: _card_grid(s, e),
    "cards": lambda s, e, c: _card_grid(s, e),
    "chevron_with_text": lambda s, e, c: _chevron_with_text(s, e),
    "chain": lambda s, e, c: _chevron_with_text(s, e),
    "panel": lambda s, e, c: _panel(s, e),
    "panels": lambda s, e, c: _panel(s, e),
    "band": lambda s, e, c: _band(s, e),
    "kicker": lambda s, e, c: _kicker(s, e, c),
    "chip": lambda s, e, c: _chip(s, e),
    "icon": lambda s, e, c: _icon(s, e),
    "arrow": lambda s, e, c: _arrow_el(s, e),
    "footnote": lambda s, e, c: _footnote_el(s, e),
    "table": lambda s, e, c: _table(s, e),
}


def element_names() -> list[str]:
    return sorted(ELEMENTS)


def render_element(slide, element: dict[str, Any], ctx: dict[str, Any]) -> None:
    """Draw one declarative element on a slide."""
    name = str(element.get("type", element.get("element", "text"))).strip().lower()
    fn = ELEMENTS.get(name)
    if fn is None:
        raise ValueError(f"unknown declarative element '{name}'; choose from: "
                         f"{', '.join(element_names())}")
    fn(slide, element, ctx)
