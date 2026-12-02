"""Reusable slide layouts built on the template master.

Each layout receives a parsed slide dict and draws fresh shapes.  No slide is
copied from the template or from an existing deck.
"""
from __future__ import annotations

import math
from typing import Any

from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches

from .primitives import (
    add_notes,
    add_para,
    arrow,
    card,
    chevron,
    chip,
    circle_number,
    footnote,
    icon,
    icon_shape,
    kicker,
    rounded,
    set_footer,
    set_title,
    textbox,
)
from .theme import (
    BLACK,
    BODY_BOTTOM,
    BODY_BOTTOM_KICKER,
    BODY_TOP,
    BRIGHT_BLUE,
    DEEP_BLUE,
    GREY,
    ICE_BLUE,
    LEFT,
    LIGHT_BLUE,
    MID_BLUE,
    ORANGE,
    WHITE,
)


def _content(prs):
    return prs.slide_masters[2].slide_layouts[10]


def add_header(slide, data: dict[str, Any]) -> float:
    """Draw title and subtitle; return the first y available for body content."""
    set_title(slide, data.get("title", ""), 22)
    subtitle = str(data.get("subtitle", "")).strip()
    if subtitle:
        lines = min(2, max(1, math.ceil(len(subtitle) / 112)))
        textbox(slide, LEFT, 1.08, 12.37, 0.30 if lines == 1 else 0.56,
                subtitle, 14, False, MID_BLUE, line_spacing=1.12)
        return 1.55 + (lines - 1) * 0.31
    return 1.55


def finish(slide, data: dict[str, Any], number: int, footer: str) -> None:
    set_footer(slide, number, footer)
    if data.get("kicker"):
        kicker(slide, str(data["kicker"]))
    if data.get("footnote"):
        footnote(slide, str(data["footnote"]), bool(data.get("kicker")))
    add_notes(slide, str(data.get("notes", "")))


def cover(prs, data: dict[str, Any], number: int, footer: str):
    slide = prs.slides.add_slide(prs.slide_masters[0].slide_layouts[0])
    title = slide.shapes.title
    title.text_frame.clear()
    add_para(title.text_frame, str(data.get("title", "")), 40, True, WHITE,
             first=True, line_spacing=0.95)
    for ph in slide.placeholders:
        idx = ph.placeholder_format.idx
        if idx == 10:
            ph.text_frame.clear()
            add_para(ph.text_frame, str(data.get("subtitle", "")), 18, False,
                     WHITE, first=True, line_spacing=1.1)
        elif idx == 13:
            ph.text_frame.clear()
            add_para(ph.text_frame, str(data.get("footer", footer)), 10, False,
                     WHITE, first=True, line_spacing=1.0)
    add_notes(slide, str(data.get("notes", "")))
    return slide


def chapter(prs, data: dict[str, Any], number: int, footer: str):
    slide = prs.slides.add_slide(prs.slide_masters[1].slide_layouts[0])
    title = slide.shapes.title
    title.text_frame.clear()
    add_para(title.text_frame, str(data.get("title", "")), 40, True, WHITE,
             first=True, line_spacing=0.95)
    add_notes(slide, str(data.get("notes", "")))
    return slide


def statement(prs, data: dict[str, Any], number: int, footer: str):
    slide = prs.slides.add_slide(_content(prs))
    top = add_header(slide, data)
    body = str(data.get("body", ""))
    panel_h = 6.11 - top
    if data.get("value"):
        panel = rounded(slide, LEFT, top, 12.37, panel_h, DEEP_BLUE)
        textbox(slide, LEFT + 0.55, top + 0.35, 4.0, 1.0, str(data["value"]), 54,
                True, BRIGHT_BLUE)
        textbox(slide, LEFT + 0.55, top + 1.30, 4.0, 0.40,
                str(data.get("label", "")), 16, True, WHITE)
        textbox(slide, 5.35, top + 0.40, 6.90, panel_h - 0.80, body, 20, False,
                WHITE, line_spacing=1.15)
    else:
        panel = rounded(slide, LEFT, top, 12.37, panel_h, DEEP_BLUE)
        textbox(slide, LEFT + 0.70, top + 0.40, 10.90, panel_h - 0.80, body, 24,
                True, WHITE, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.15)
    finish(slide, data, number, footer)
    return slide


def _card_height(items: list[dict[str, Any]], width: float) -> float:
    """Estimate the height a card needs at 14pt, with a comfortable minimum."""
    chars_per_line = max(22, int(width * 9.2))
    lines = 2
    for item in items:
        text = str(item.get("description", ""))
        lines = max(lines, math.ceil(len(text) / chars_per_line))
    # top inset + title + gap + body lines + bottom inset
    return 0.28 + 0.34 + 0.07 + lines * 0.235 + 0.28


def cards(prs, data: dict[str, Any], number: int, footer: str):
    slide = prs.slides.add_slide(_content(prs))
    top_limit = add_header(slide, data)
    items = data.get("cards", []) or []
    columns = int(data.get("columns", 3))
    if columns not in (2, 3, 4):
        raise ValueError(f"cards columns must be 2, 3 or 4, got {columns}")
    rows = (len(items) + columns - 1) // columns
    gap = 0.22
    width = (12.37 - gap * (columns - 1)) / columns
    bottom_limit = BODY_BOTTOM_KICKER if data.get("kicker") else BODY_BOTTOM
    available = bottom_limit - top_limit
    if rows == 1:
        height = min(available, max(2.45, _card_height(items, width)))
        top = top_limit + (available - height) / 2
    else:
        height = (available - gap * (rows - 1)) / rows
        top = top_limit
    for i, item in enumerate(items):
        col = i % columns
        row = i // columns
        x = LEFT + col * (width + gap)
        y = top + row * (height + gap)
        num = str(i + 1) if data.get("numbered") else None
        fill = LIGHT_BLUE if i % 2 else ICE_BLUE
        card(slide, x, y, width, height, str(item.get("title", "")),
             str(item.get("description", "")), fill=fill, number=num,
             number_fill=ORANGE if data.get("accent_numbers") else DEEP_BLUE,
             valign="middle",
             icon_name=str(item.get("icon", "")).strip() or None)
    finish(slide, data, number, footer)
    return slide


def _panel(slide, x: float, y: float, w: float, h: float, panel: dict[str, Any],
           number_fill=DEEP_BLUE, row_h: float = 0.82) -> None:
    fill = panel.get("fill", ICE_BLUE)
    shp = rounded(slide, x, y, w, h, fill)
    tf = shp.text_frame
    tf.clear()
    add_para(tf, str(panel.get("header", "")), 16, True, DEEP_BLUE, first=True,
             space_after=5, line_spacing=1.0)
    if panel.get("note"):
        add_para(tf, str(panel["note"]), 12, False, MID_BLUE, space_after=8,
                 line_spacing=1.0)
    items = panel.get("items", []) or []
    row_y = y + (0.92 if panel.get("note") else 0.72)
    for i, item in enumerate(items):
        if isinstance(item, dict):
            circle_number(slide, x + 0.28, row_y + 0.08, str(i + 1), number_fill,
                          0.28, 11)
            textbox(slide, x + 0.66, row_y + 0.03, w - 0.92, 0.28,
                    str(item.get("title", "")), 13.5, True, DEEP_BLUE)
            textbox(slide, x + 0.28, row_y + 0.34, w - 0.56,
                    max(0.34, row_h - 0.34),
                    str(item.get("description", "")), 12.5, False, BLACK,
                    line_spacing=1.08)
            row_y += row_h
        else:
            textbox(slide, x + 0.28, row_y, w - 0.56, 0.42,
                    "•  " + str(item), 12.5, False, BLACK)
            row_y += 0.40


def _panel_height(panel: dict[str, Any]) -> float:
    items = panel.get("items") or []
    row = 0.82 if items and isinstance(items[0], dict) else 0.40
    return 0.35 + (0.25 if panel.get("note") else 0) + len(items) * row + 0.28


def two_col(prs, data: dict[str, Any], number: int, footer: str):
    slide = prs.slides.add_slide(_content(prs))
    body_top = add_header(slide, data)
    panels = data.get("panels", []) or []
    if len(panels) != 2:
        raise ValueError("two_col needs exactly two panels")
    bottom_limit = BODY_BOTTOM_KICKER if data.get("kicker") else BODY_BOTTOM
    available = bottom_limit - body_top
    h = min(available, max(2.55, max(_panel_height(p) for p in panels)))
    top = body_top + (available - h) / 2
    _panel(slide, LEFT, top, 6.06, h, panels[0])
    _panel(slide, 6.78, top, 6.06, h, panels[1])
    finish(slide, data, number, footer)
    return slide


def bridge(prs, data: dict[str, Any], number: int, footer: str):
    slide = prs.slides.add_slide(_content(prs))
    body_top = add_header(slide, data)
    left = data.get("left", {}) or {}
    right = data.get("right", {}) or {}
    band_y = 5.18 if body_top > 1.70 else 5.05
    panel_h = max(2.65, band_y - 0.18 - body_top)
    _panel(slide, LEFT, body_top, 6.06, panel_h, left, number_fill=DEEP_BLUE,
           row_h=0.74)
    _panel(slide, 6.78, body_top, 6.06, panel_h, right, number_fill=ORANGE,
           row_h=0.74)
    band = data.get("bridge", {}) or {}
    rounded(slide, LEFT, band_y, 12.37, 1.12, DEEP_BLUE)
    textbox(slide, 0.72, band_y + 0.12, 2.0, 0.24,
            str(band.get("label", "THE CONNECTION")), 9, True, BRIGHT_BLUE)
    textbox(slide, 0.72, band_y + 0.37, 2.7, 0.30,
            str(band.get("center", "Semantic layer")), 13.5, True, WHITE)
    labels = [str(band.get("left", "Business definition")),
              str(band.get("center_chip", band.get("center", "Semantic layer"))),
              str(band.get("right", "Data and joins"))]
    fill = [WHITE, ORANGE, WHITE]
    color = [DEEP_BLUE, WHITE, DEEP_BLUE]
    widths = [1.85, 2.00, 1.85]
    x = 3.58
    for i in range(3):
        chip(slide, x, band_y + 0.10, widths[i], 0.34, labels[i], fill[i], color[i],
             11.5)
        if i < 2:
            arrow(slide, x + widths[i] + 0.06, band_y + 0.14, 0.22, 0.26)
        x += widths[i] + 0.34
    textbox(slide, 3.58, band_y + 0.55, 8.75, 0.34, str(band.get("caption", "")),
            11.5, False, WHITE, line_spacing=1.0)
    finish(slide, data, number, footer)
    return slide


def process(prs, data: dict[str, Any], number: int, footer: str):
    slide = prs.slides.add_slide(_content(prs))
    body_top = add_header(slide, data)
    steps = data.get("steps", []) or []
    n = len(steps)
    if n < 3 or n > 5:
        raise ValueError("process needs 3 to 5 steps")
    bottom = BODY_BOTTOM_KICKER if data.get("kicker") else BODY_BOTTOM
    band_y = None
    if data.get("band"):
        band_y = bottom - 0.52
    gap = 0.04
    width = (12.37 - gap * (n - 1)) / n
    chars = max(16, int((width - 0.30) * 8.6))
    lines = max(2, math.ceil(max(len(str(s.get("detail", ""))) for s in steps) / chars))
    detail_h = 1.85 if lines <= 4 else min(2.30, 0.40 + lines * 0.25)
    block_h = 0.60 + 0.02 + 0.40 + 0.12 + detail_h
    block_bottom = band_y - 0.22 if band_y is not None else bottom
    top = body_top + max(0.0, (block_bottom - body_top - block_h) / 2)
    for i, step in enumerate(steps):
        x = LEFT + i * (width + gap)
        chevron(slide, x, top, width, 0.60, str(step.get("label", "")),
                first=(i == 0))
        rounded(slide, x, top + 0.62, width, 0.40, LIGHT_BLUE, inset=0.08)
        textbox(slide, x + 0.08, top + 0.66, width - 0.16, 0.30,
                str(step.get("system", "")), 10.5, True, DEEP_BLUE,
                align=PP_ALIGN.CENTER)
        detail_top = top + 1.14
        rounded(slide, x, detail_top, width, detail_h, ICE_BLUE, inset=0.14)
        textbox(slide, x + 0.14, detail_top + 0.08, width - 0.28,
                detail_h - 0.16, str(step.get("detail", "")), 13, False,
                BLACK, line_spacing=1.10, anchor=MSO_ANCHOR.MIDDLE)
    if band_y is not None:
        rounded(slide, LEFT, band_y, 12.37, 0.52, MID_BLUE, inset=0.20)
        textbox(slide, LEFT + 0.30, band_y + 0.10, 11.77, 0.30,
                str(data["band"]), 14, True, WHITE, align=PP_ALIGN.CENTER)
    finish(slide, data, number, footer)
    return slide


def timeline(prs, data: dict[str, Any], number: int, footer: str):
    slide = prs.slides.add_slide(_content(prs))
    body_top = add_header(slide, data)
    milestones = data.get("milestones", []) or []
    n = len(milestones)
    if n < 3 or n > 5:
        raise ValueError("timeline needs 3 to 5 milestones")
    bottom = BODY_BOTTOM_KICKER if data.get("kicker") else BODY_BOTTOM
    gap = 0.19
    width = (12.37 - gap * (n - 1)) / n
    chars = max(18, int((width - 0.20) * 8.6))
    lines = max(2, math.ceil(max(len(str(m.get("detail", ""))) for m in milestones) / chars))
    chevron_h = 1.70
    detail_h = 1.35 if lines <= 3 else min(1.85, 0.25 + lines * 0.25)
    block_h = chevron_h + 0.18 + detail_h
    top = body_top + max(0.0, (bottom - body_top - block_h) / 2)
    for i, item in enumerate(milestones):
        x = LEFT + i * (width + gap)
        chevron(slide, x, top, width, chevron_h, str(item.get("label", "")),
                first=(i == 0), date=str(item.get("date", "")), size=13.5)
        if item.get("detail"):
            textbox(slide, x + 0.10, top + chevron_h + 0.18, width - 0.20,
                    detail_h, str(item["detail"]), 13.5, False, BLACK,
                    line_spacing=1.12)
    finish(slide, data, number, footer)
    return slide


def table(prs, data: dict[str, Any], number: int, footer: str):
    slide = prs.slides.add_slide(_content(prs))
    body_top = add_header(slide, data)
    columns = [str(c) for c in data.get("columns", [])]
    rows = data.get("rows", []) or []
    widths = data.get("widths") or [12.37 / max(1, len(columns))] * len(columns)
    if len(widths) != len(columns):
        raise ValueError("table widths must match columns")
    total = sum(widths)
    widths = [w * 12.37 / total for w in widths]
    header_y = body_top
    row_h = 0.54
    header_h = 0.40
    rounded(slide, LEFT, header_y, 12.37, header_h, DEEP_BLUE, inset=0.12)
    for i, col in enumerate(columns):
        x = LEFT + sum(widths[:i])
        textbox(slide, x + 0.14, header_y + 0.08, widths[i] - 0.28, 0.26, col,
                10.5, True, WHITE)
    bar = data.get("bar") or {}
    highlight = set(str(v) for v in data.get("highlight", []))
    for r, row in enumerate(rows):
        y = header_y + header_h + r * row_h
        is_high = str(row[0]) in highlight
        fill = LIGHT_BLUE if is_high else (GREY if r % 2 else ICE_BLUE)
        rounded(slide, LEFT, y + 0.03, 12.37, row_h - 0.06, fill, inset=0.12)
        for i, cell in enumerate(row):
            x = LEFT + sum(widths[:i])
            if bar and i == int(bar.get("column", 2)):
                max_v = float(bar.get("max", 5))
                val = float(cell)
                track_x = x + 0.16
                track_w = widths[i] - 1.18
                rounded(slide, track_x, y + 0.21, track_w, 0.12, WHITE, radius_pt=6,
                        inset=0)
                rounded(slide, track_x, y + 0.21, track_w * min(1.0, val / max_v), 0.12,
                        ORANGE if is_high else DEEP_BLUE, radius_pt=6, inset=0)
                textbox(slide, x + widths[i] - 0.86, y + 0.10, 0.66, 0.30,
                        f"{val:g}", 11, True, ORANGE if is_high else DEEP_BLUE,
                        align=PP_ALIGN.RIGHT)
            else:
                textbox(slide, x + 0.14, y + 0.10, widths[i] - 0.28, row_h - 0.16,
                        str(cell), 11, is_high, BLACK, line_spacing=1.0)
    if data.get("band"):
        by = header_y + header_h + len(rows) * row_h + 0.18
        rounded(slide, LEFT, by, 12.37, 0.46, DEEP_BLUE, inset=0.20)
        textbox(slide, LEFT + 0.30, by + 0.10, 11.77, 0.28, str(data["band"]), 12.5,
                True, WHITE, align=PP_ALIGN.CENTER)
    finish(slide, data, number, footer)
    return slide


def agenda(prs, data: dict[str, Any], number: int, footer: str):
    slide = prs.slides.add_slide(_content(prs))
    top = add_header(slide, data)
    items = data.get("items", []) or []
    row_h = 0.70
    for i, item in enumerate(items):
        y = top + i * (row_h + 0.06)
        fill = LIGHT_BLUE if i % 2 else ICE_BLUE
        rounded(slide, LEFT, y, 12.37, row_h, fill, inset=0.16)
        circle_number(slide, LEFT + 0.22, y + 0.18, str(item.get("number", i + 1)),
                      DEEP_BLUE, 0.34, 11)
        textbox(slide, LEFT + 0.72, y + 0.12, 7.2, 0.28, str(item.get("title", "")),
                13.5, True, DEEP_BLUE)
        textbox(slide, LEFT + 0.72, y + 0.40, 7.6, 0.24,
                str(item.get("description", "")), 11.5, False, BLACK)
        if item.get("status"):
            chip(slide, 10.35, y + 0.18, 1.65, 0.32, str(item["status"]),
                 MID_BLUE if item.get("status_live") else GREY,
                 WHITE if item.get("status_live") else DEEP_BLUE, 9.5)
    finish(slide, data, number, footer)
    return slide


def metrics(prs, data: dict[str, Any], number: int, footer: str):
    slide = prs.slides.add_slide(_content(prs))
    body_top = add_header(slide, data)
    items = data.get("metrics", []) or []
    n = len(items)
    gap = 0.22
    width = (12.37 - gap * (n - 1)) / max(1, n)
    for i, item in enumerate(items):
        x = LEFT + i * (width + gap)
        rounded(slide, x, body_top + 0.10, width, 3.60,
                ICE_BLUE if i % 2 == 0 else LIGHT_BLUE, inset=0.28)
        if item.get("icon"):
            icon(slide, x + width - 0.68, body_top + 0.28, 0.40,
                 str(item["icon"]), DEEP_BLUE)
        textbox(slide, x + 0.28, body_top + 0.40, width - 0.56, 0.80,
                str(item.get("value", "")), 40, True, DEEP_BLUE, line_spacing=0.95)
        textbox(slide, x + 0.28, body_top + 1.35, width - 0.56, 0.36,
                str(item.get("label", "")), 16, True, DEEP_BLUE)
        textbox(slide, x + 0.28, body_top + 1.80, width - 0.56, 1.55,
                str(item.get("note", "")), 13, False, BLACK, line_spacing=1.10)
    finish(slide, data, number, footer)
    return slide


def _composite_row(slide, row: dict[str, Any], x: float, y: float, w: float,
                   h: float) -> None:
    """Draw one compact region of a composite slide."""
    kind = str(row.get("type", "text")).lower()
    if kind == "cards":
        items = row.get("items") or []
        n = max(1, len(items))
        gap = 0.12
        cw = (w - gap * (n - 1)) / n
        for i, item in enumerate(items):
            cx = x + i * (cw + gap)
            rounded(slide, cx, y, cw, h, LIGHT_BLUE if i % 2 else ICE_BLUE,
                    inset=0.12)
            name = str(item.get("icon", "")).strip()
            if name:
                icon(slide, cx + 0.14, y + 0.10, 0.30, name, DEEP_BLUE)
            tx = cx + (0.52 if name else 0.14)
            textbox(slide, tx, y + 0.09, cw - (tx - cx) - 0.12, 0.26,
                    str(item.get("title", "")), 12, True, DEEP_BLUE)
            textbox(slide, cx + 0.14, y + 0.38, cw - 0.28, max(0.24, h - 0.44),
                    str(item.get("description", "")), 10.5, False, BLACK,
                    line_spacing=1.06)
    elif kind == "chain":
        items = row.get("items") or []
        n = max(1, len(items))
        gap = 0.08
        cw = (w - gap * (n - 1)) / n
        chev_h = min(0.48, h * 0.50)
        for i, item in enumerate(items):
            cx = x + i * (cw + gap)
            chevron(slide, cx, y, cw, chev_h, str(item.get("label", "")),
                    first=(i == 0), size=11)
            sub = str(item.get("sub", ""))
            if sub:
                rounded(slide, cx, y + chev_h + 0.03, cw, h - chev_h - 0.03,
                        LIGHT_BLUE, inset=0.06)
                textbox(slide, cx + 0.08, y + chev_h + 0.06, cw - 0.16,
                        h - chev_h - 0.09, sub, 9.5, False, BLACK,
                        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
                        line_spacing=1.0)
    elif kind == "panels":
        items = row.get("items") or []
        n = max(1, len(items))
        gap = 0.16
        pw = (w - gap * (n - 1)) / n
        for i, panel in enumerate(items):
            px = x + i * (pw + gap)
            rounded(slide, px, y, pw, h, ICE_BLUE if i % 2 == 0 else GREY,
                    inset=0.14)
            textbox(slide, px + 0.16, y + 0.09, pw - 0.32, 0.24,
                    str(panel.get("header", "")), 11.5, True, DEEP_BLUE)
            lines = panel.get("items") or []
            ty = y + 0.36
            for line in lines:
                textbox(slide, px + 0.16, ty, pw - 0.32, 0.26,
                        "•  " + str(line), 9.5, False, BLACK, line_spacing=1.0)
                ty += min(0.28, max(0.16, (h - 0.42) / max(1, len(lines))))
    elif kind == "chips":
        items = row.get("items") or []
        n = max(1, len(items))
        gap = 0.16
        cw = min(2.6, (w - gap * (n - 1)) / n)
        for i, item in enumerate(items):
            chip(slide, x + i * (cw + gap), y, cw, h, str(item), DEEP_BLUE,
                 WHITE, 10.5)
    elif kind == "band":
        rounded(slide, x, y, w, h, MID_BLUE, inset=0.18)
        textbox(slide, x + 0.24, y, w - 0.48, h, str(row.get("text", "")),
                11.5, True, WHITE, anchor=MSO_ANCHOR.MIDDLE,
                align=PP_ALIGN.CENTER, line_spacing=1.0)
    else:
        textbox(slide, x, y, w, h, str(row.get("text", "")), 11.5, True,
                DEEP_BLUE, anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER)


def _composite_height(row: dict[str, Any]) -> float:
    kind = str(row.get("type", "text")).lower()
    items = row.get("items") or []
    if kind == "cards":
        return max(1.05, min(1.55, 0.46 + max(1, len(items)) * 0.24))
    if kind == "chain":
        return 1.05
    if kind == "panels":
        most = max((len(p.get("items") or []) for p in items), default=2)
        return max(0.95, 0.40 + most * 0.30)
    if kind == "chips":
        return 0.42
    if kind == "band":
        return 0.48
    return 0.42


def composite(prs, data: dict[str, Any], number: int, footer: str):
    """A compact multi-region slide: cards, chains, panels, chips and bands.

    Each `rows:` entry is one stacked region. This preserves content from
    complex multi-region slides without losing any of it into speaker notes.
    """
    slide = prs.slides.add_slide(_content(prs))
    top = add_header(slide, data)
    bottom = BODY_BOTTOM_KICKER if data.get("kicker") else BODY_BOTTOM
    rows = data.get("rows") or []
    if not rows:
        raise ValueError("composite needs rows")
    gap = 0.10
    natural = sum(_composite_height(r) for r in rows) + gap * (len(rows) - 1)
    scale = min(1.0, (bottom - top) / max(0.01, natural))
    y = top
    for row in rows:
        h = _composite_height(row) * scale
        _composite_row(slide, row, LEFT, y, 12.37, h)
        y += h + gap
    finish(slide, data, number, footer)
    return slide


LAYOUTS = {
    "cover": cover,
    "composite": composite,
    "chapter": chapter,
    "statement": statement,
    "cards": cards,
    "two_col": two_col,
    "bridge": bridge,
    "process": process,
    "timeline": timeline,
    "table": table,
    "agenda": agenda,
    "metrics": metrics,
}
