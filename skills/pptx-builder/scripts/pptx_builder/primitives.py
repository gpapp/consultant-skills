"""Low-level shape and text primitives.

Everything here is generic: it knows the palette, type scale and the template's
radius rule, but nothing about any specific deck narrative.
"""
from __future__ import annotations

import math
from pathlib import Path

from lxml import etree
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, PP_PLACEHOLDER
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

from .theme import (
    BLACK,
    BRIGHT_BLUE,
    CARD_BODY_SIZE,
    CARD_TITLE_SIZE,
    DEEP_BLUE,
    FONT,
    FOOTNOTE_SIZE,
    ICE_BLUE,
    KICKER_HEIGHT,
    KICKER_SIZE,
    KICKER_Y,
    LEFT,
    MID_BLUE,
    WHITE,
)
from . import icons as iconlib
from .icons import DEFAULT_FAMILY
from .svg_picture import add_svg_picture


def fmt_run(run, size: float = 14, bold: bool = False, color: RGBColor = BLACK,
            italic: bool = False) -> None:
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color


def no_bullet(p) -> None:
    pPr = p._p.get_or_add_pPr()
    for tag in ("a:buChar", "a:buAutoNum", "a:buFont", "a:buNone"):
        for el in pPr.findall(qn(tag)):
            pPr.remove(el)
    pPr.insert_element_before(
        pPr.makeelement(qn("a:buNone"), {}),
        "a:tabLst", "a:defRPr", "a:extLst",
    )


def add_para(tf, text: str, size: float = 14, bold: bool = False,
             color: RGBColor = BLACK, first: bool = False,
             align=PP_ALIGN.LEFT, anchor=None, space_before: float = 0,
             space_after: float = 0, line_spacing: float = 1.1,
             italic: bool = False) -> None:
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.space_before = Pt(space_before)
    p.space_after = Pt(space_after)
    p.line_spacing = line_spacing
    r = p.add_run()
    r.text = text
    fmt_run(r, size, bold, color, italic)
    no_bullet(p)


def textbox(slide, x: float, y: float, w: float, h: float, text: str,
            size: float = 14, bold: bool = False, color: RGBColor = BLACK,
            align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line_spacing: float = 1.1,
            italic: bool = False):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    tf.clear()
    add_para(tf, text, size, bold, color, first=True, align=align,
             line_spacing=line_spacing, italic=italic)
    return tb


def rounded(slide, x: float, y: float, w: float, h: float, fill: RGBColor,
            radius_pt: float = 10, inset: float = 0.28,
            line_color: RGBColor | None = None, line_width: float = 0.75):
    shp = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h),
    )
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if line_color is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line_color
        shp.line.width = Pt(line_width)
    shp.shadow.inherit = False
    try:
        shp.adjustments[0] = min(0.5, (radius_pt / 72.0) / min(w, h))
    except Exception:
        pass
    tf = shp.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = Inches(inset)
    tf.margin_right = Inches(inset)
    tf.margin_top = Inches(min(0.22, inset))
    tf.margin_bottom = Inches(min(0.18, inset))
    tf.vertical_anchor = MSO_ANCHOR.TOP
    return shp


# Friendly names for PowerPoint's built-in shape glyphs.  Only members that
# exist in python-pptx 1.0.2 are listed.  These are native Office shapes, not
# custom-drawn artwork, so they stay editable and inherit the theme.
ICON_SHAPES: dict[str, MSO_SHAPE] = {
    "database": MSO_SHAPE.CAN,
    "data": MSO_SHAPE.CAN,
    "archive": MSO_SHAPE.CAN,
    "process": MSO_SHAPE.GEAR_6,
    "process9": MSO_SHAPE.GEAR_9,
    "gear": MSO_SHAPE.GEAR_6,
    "document": MSO_SHAPE.FOLDED_CORNER,
    "file": MSO_SHAPE.FOLDED_CORNER,
    "flash": MSO_SHAPE.LIGHTNING_BOLT,
    "bolt": MSO_SHAPE.LIGHTNING_BOLT,
    "cloud": MSO_SHAPE.CLOUD,
    "heart": MSO_SHAPE.HEART,
    "star": MSO_SHAPE.STAR_5_POINT,
    "sun": MSO_SHAPE.SUN,
    "moon": MSO_SHAPE.MOON,
    "person": MSO_SHAPE.SMILEY_FACE,
    "people": MSO_SHAPE.SMILEY_FACE,
    "no": MSO_SHAPE.NO_SYMBOL,
    "plaque": MSO_SHAPE.PLAQUE,
    "sync": MSO_SHAPE.CIRCULAR_ARROW,
    "refresh": MSO_SHAPE.CIRCULAR_ARROW,
    "bidirectional": MSO_SHAPE.LEFT_RIGHT_ARROW,
    "vertical": MSO_SHAPE.UP_DOWN_ARROW,
    "chevron": MSO_SHAPE.CHEVRON,
    "flag": MSO_SHAPE.PENTAGON,
    "circle": MSO_SHAPE.OVAL,
    "square": MSO_SHAPE.RECTANGLE,
    "rounded": MSO_SHAPE.ROUNDED_RECTANGLE,
    "diamond": MSO_SHAPE.DIAMOND,
    "funnel": MSO_SHAPE.TRAPEZOID,
    "hexagon": MSO_SHAPE.HEXAGON,
    "donut": MSO_SHAPE.DONUT,
    "arc": MSO_SHAPE.BLOCK_ARC,
    "pie": MSO_SHAPE.PIE,
    "reverse": MSO_SHAPE.LINE_INVERSE,
    "bent_arrow": MSO_SHAPE.BENT_ARROW,
    "down": MSO_SHAPE.CURVED_DOWN_ARROW,
    "right": MSO_SHAPE.RIGHT_ARROW,
    "down_arrow": MSO_SHAPE.DOWN_ARROW,
    "up": MSO_SHAPE.UP_ARROW,
    "left": MSO_SHAPE.LEFT_ARROW,
}

DEFAULT_ICON = MSO_SHAPE.DIAMOND

# Real line-art icons extracted from the template's icon pages 57-62.  Each
# PNG is a transparent Deep Blue glyph; the SVG twin in the template is the
# editable vector.  The PNGs live with the templates so this skill works when
# a deck's working folder is removed.  See scripts/extract_template_icons.py
# and the Icon Library section of the template guidance.
def _find_workspace_root(start: Path) -> Path | None:
    for parent in [start, *start.parents]:
        if (parent / "10 Templates").is_dir():
            return parent
    return None


_ROOT = _find_workspace_root(Path(__file__).resolve().parent)
TEMPLATE_ICON_DIR = (_ROOT / "10 Templates" / "assets" / "icons") if _ROOT else None

# Legacy shape-glyph names -> template icon filenames.  Keeps older decks
# working while letting new decks use the semantic template names directly.
ICON_ALIASES: dict[str, str] = {
    "database": "coin-stack", "data": "coin-stack",
    "archive": "archive-box", "document": "document", "file": "document",
    "process": "gear", "process9": "gear", "gear": "gear",
    "flash": "puzzle", "bolt": "puzzle",
    "cloud": "globe", "star": "star", "person": "person", "people": "people",
    "no": "shield-lock", "plaque": "shield", "hexagon": "link",
    "flag": "flag", "sync": "gear", "refresh": "gear",
}


def _template_icon_path(name: str | None, white: bool = False) -> Path | None:
    """Resolve an icon name to an extracted template PNG, if one exists.

    With ``white=True`` the White variant (for dark/Deep Blue backplates) is
    returned instead of the default Deep Blue glyph.
    """
    if not name or TEMPLATE_ICON_DIR is None:
        return None
    key = ICON_ALIASES.get(str(name).strip().lower(), str(name).strip().lower())
    filename = key + ("-white.png" if white else ".png")
    candidate = TEMPLATE_ICON_DIR / filename
    return candidate if candidate.is_file() else None


def icon_shape(name: str | None) -> MSO_SHAPE:
    """Resolve a friendly icon name to a built-in MSO_SHAPE glyph."""
    if not name:
        return DEFAULT_ICON
    return ICON_SHAPES.get(str(name).strip().lower(), DEFAULT_ICON)


def _symbol_typeface(run, typeface: str) -> None:
    """Pin the East-Asian and complex-script slots to the glyph font.

    PowerPoint resolves a Private Use Area codepoint against the script of the
    run, so without ``a:ea`` and ``a:cs`` a glyph can fall back to a text font
    and draw as an empty box on another machine.
    """
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rPr, qn(tag))
        el.set("typeface", typeface)


def _plate(slide, x: float, y: float, size: float, fill: RGBColor,
           plate: str = "circle"):
    shape = MSO_SHAPE.OVAL if plate == "circle" else MSO_SHAPE.ROUNDED_RECTANGLE
    shp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(size), Inches(size))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.line.fill.background()
    shp.shadow.inherit = False
    if plate != "circle":
        try:
            shp.adjustments[0] = 0.24
        except Exception:
            pass
    return shp


def glyph_chip(slide, x: float, y: float, size: float, concept: str,
               family: str = DEFAULT_FAMILY, fill: RGBColor | None = DEEP_BLUE,
               colour: RGBColor = WHITE, plate: str = "rounded",
               glyph_scale: float = 0.52):
    """Draw a glyph-font icon on a plate, or return ``None`` if unresolvable.

    The run carries the family in ``a:latin``, ``a:ea`` and ``a:cs`` so the
    codepoint cannot be substituted by a text font.  Callers should have
    validated the family and the codepoint first; see ``validate.py``.
    """
    entry = iconlib.resolve(concept)
    glyph = entry.glyph(family) if entry is not None else None
    if not glyph:
        return None
    if fill is not None:
        _plate(slide, x, y, size, fill, plate)
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(size), Inches(size))
    tf = box.text_frame
    tf.word_wrap = False
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    para = tf.paragraphs[0]
    para.alignment = PP_ALIGN.CENTER
    run = para.add_run()
    run.text = glyph
    font = run.font
    font.name = iconlib.family_font(family)
    font.size = Pt(max(8.0, size * 72.0 * glyph_scale))
    font.color.rgb = colour
    _symbol_typeface(run, iconlib.family_font(family))
    return box


def icon(slide, x: float, y: float, size: float, name: str | None = None,
         color: RGBColor = MID_BLUE, backplate: RGBColor | None = WHITE,
         white: bool = False, pad_ratio: float = 0.06,
         graphic: str | None = None, family: str = DEFAULT_FAMILY,
         plate: str = "rounded"):
    """Draw an icon for a concept name, choosing the best available mechanism.

    ``graphic`` selects the mechanism explicitly:

    - ``"svg"``  — vector asset, recoloured, embedded with a raster fallback;
      portable to Mac and the web, needs the assets fetched once.
    - ``"png"``  — the template's own line-art PNG (the historic behaviour).
    - ``"glyph"`` — a Segoe Fluent Icons or Segoe MDL2 Assets character.
    - ``None``   — template PNG when the template has one, else a glyph chip,
      else the old ``MSO_SHAPE`` fallback, so existing decks keep building and
      no deck silently changes appearance when SVG assets appear on disk.
    """
    mode = str(graphic or "").strip().lower()
    if mode in ("", "auto"):
        mode = ""
    if mode not in ("", "svg", "png", "glyph"):
        mode = ""

    if mode == "svg":
        markup = iconlib.svg_markup(name, str(color))
        if markup is not None:
            pad = size * pad_ratio
            if backplate is not None:
                _plate(slide, x, y, size, backplate, "circle")
            return add_svg_picture(slide, markup, x + pad, y + pad,
                                   size - 2 * pad, size - 2 * pad)

    if mode in ("", "png"):
        image = _template_icon_path(name, white=white)
        if image is not None:
            if backplate is not None:
                _plate(slide, x, y, size, backplate, "circle")
            pad = size * pad_ratio
            return slide.shapes.add_picture(
                str(image), Inches(x + pad), Inches(y + pad),
                Inches(size - 2 * pad), Inches(size - 2 * pad)
            )

    if mode in ("svg", "glyph"):
        chip = glyph_chip(slide, x, y, size, name or "", family=family,
                          fill=backplate, colour=color, plate=plate)
        if chip is not None:
            return chip
        if mode == "glyph":
            return None

    inset = size * 0.18 if backplate is not None else 0.0
    gs = size - 2 * inset
    shp = slide.shapes.add_shape(
        icon_shape(name), Inches(x + inset), Inches(y + inset),
        Inches(gs), Inches(gs)
    )
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    shp.line.fill.background()
    shp.shadow.inherit = False
    tf = shp.text_frame
    tf.clear()
    return shp


def circle_number(slide, x: float, y: float, number: str, fill: RGBColor,
                  diameter: float = 0.32, size: float = 12) -> None:
    shp = slide.shapes.add_shape(
        MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(diameter), Inches(diameter)
    )
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.line.fill.background()
    shp.shadow.inherit = False
    tf = shp.text_frame
    tf.word_wrap = False
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.clear()
    add_para(tf, str(number), size, True, WHITE, first=True,
             align=PP_ALIGN.CENTER, line_spacing=1.0)


def _contrast_plate(fill: RGBColor) -> RGBColor:
    """Return a circular backplate colour that contrasts with the card fill."""
    return ICE_BLUE if fill == WHITE else WHITE


def card(slide, x: float, y: float, w: float, h: float, title: str,
         description: str, fill=ICE_BLUE, number: str | None = None,
         number_fill=DEEP_BLUE, title_color=DEEP_BLUE,
         valign: str = "top", icon_name: str | None = None,
         body_color: RGBColor | None = None,
         icon_graphic: str | None = None, icon_family: str = DEFAULT_FAMILY,
         icon_plate: str = "rounded"):
    """Draw a card.  ``valign='middle'`` centres the title/body block.

    If ``icon_name`` is given, a template icon on a contrasting circle
    replaces the number badge at the head of the card. The icon is centred
    on the title line and sized slightly larger than the title font.
    """
    shp = rounded(slide, x, y, w, h, fill)
    # On a dark card fill the body copy must be light to stay readable.
    desc_color = body_color if body_color is not None else (
        WHITE if fill == DEEP_BLUE else BLACK
    )
    if number or icon_name:
        body_w = w - 1.0
        # The badge consumes ~1 inch, so a 5-column card leaves very little
        # width for the title. Shrink the title font on narrow cards so a long
        # title fits in 1-2 lines instead of wrapping into 3 and pushing the
        # description past the card's bottom edge.
        if body_w < 1.15:
            title_size, chars_per_in, line_h = 11, 12.0, 0.19
        elif body_w < 1.9:
            title_size, chars_per_in, line_h = 13, 10.0, 0.20
        else:
            title_size, chars_per_in, line_h = CARD_TITLE_SIZE, 8.0, 0.23
        title_chars = max(8, int(body_w * chars_per_in))
        title_lines = max(1, math.ceil(len(title) / title_chars))
        title_h = title_lines * line_h
        desc_chars = max(14, int((w - 0.56) * 9.2))
        desc_lines = max(1, math.ceil(len(description) / desc_chars))
        desc_h = desc_lines * 0.235
        content_h = title_h + 0.07 + desc_h
        start = y + max(0.20, (h - content_h) / 2) if valign == "middle" else y + 0.26
        if icon_name:
            # Centre the icon on the title line.  A small Deep Blue circle with
            # a White glyph reads as a consistent, on-brand badge on any card.
            ic = min(0.38, max(0.32, title_size / 72 * 1.8))
            badge_y = max(y + 0.08, start + (title_h - ic) / 2)
            icon(slide, x + 0.26, badge_y, ic, icon_name, WHITE,
                 backplate=DEEP_BLUE, white=True, pad_ratio=0.20,
                 graphic=icon_graphic, family=icon_family, plate=icon_plate)
            text_x = x + 0.26 + ic + 0.14
            text_w = w - (text_x - x) - 0.18
            title_y = badge_y + (ic - title_h) / 2
            desc_y = max(start + title_h + 0.07, badge_y + ic + 0.04)
        else:
            circle_number(slide, x + 0.28, start + 0.03, number, number_fill)
            text_x = x + 0.72
            text_w = body_w
            title_y = start
            desc_y = start + title_h + 0.07
        textbox(slide, text_x, title_y, text_w, title_h,
                title, title_size, True, title_color, line_spacing=1.0)
        textbox(slide, x + 0.28, desc_y, w - 0.56,
                max(0.32, y + h - desc_y - 0.12),
                description, CARD_BODY_SIZE, False, desc_color, line_spacing=1.12)
    else:
        tf = shp.text_frame
        tf.clear()
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE if valign == "middle" else MSO_ANCHOR.TOP
        add_para(tf, title, CARD_TITLE_SIZE, True, title_color, first=True,
                 space_after=7, line_spacing=1.0)
        add_para(tf, description, CARD_BODY_SIZE, False, desc_color,
                 space_after=0, line_spacing=1.12)
    return shp


def chip(slide, x: float, y: float, w: float, h: float, text: str,
         fill: RGBColor, color: RGBColor = WHITE, size: float = 11.5,
         bold: bool = True):
    shp = rounded(slide, x, y, w, h, fill, inset=0.10)
    tf = shp.text_frame
    tf.clear()
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    add_para(tf, text, size, bold, color, first=True, align=PP_ALIGN.CENTER,
             line_spacing=1.0)
    return shp


def arrow(slide, x: float, y: float, w: float = 0.28, h: float = 0.34):
    shp = slide.shapes.add_shape(
        MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shp.fill.solid()
    shp.fill.fore_color.rgb = BRIGHT_BLUE
    shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def chevron(slide, x: float, y: float, w: float, h: float, label: str,
            first: bool = False, date: str | None = None, size: float = 12):
    shp = slide.shapes.add_shape(
        MSO_SHAPE.PENTAGON if first else MSO_SHAPE.CHEVRON,
        Inches(x), Inches(y), Inches(w), Inches(h),
    )
    shp.fill.solid()
    shp.fill.fore_color.rgb = DEEP_BLUE
    shp.line.fill.background()
    shp.shadow.inherit = False
    if not first:
        try:
            shp.adjustments[0] = 0.34
        except Exception:
            pass
    tf = shp.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.clear()
    if date:
        add_para(tf, date, size, True, BRIGHT_BLUE, first=True,
                 align=PP_ALIGN.CENTER, line_spacing=0.95)
        add_para(tf, label, size, False, WHITE, align=PP_ALIGN.CENTER,
                 line_spacing=0.95)
    else:
        add_para(tf, label, size, True, WHITE, first=True,
                 align=PP_ALIGN.CENTER, line_spacing=0.95)
    return shp


def set_title(slide, title: str, size: float = 22) -> None:
    t = slide.shapes.title
    if t is None:
        raise ValueError("slide has no title placeholder")
    t.left, t.top = Inches(LEFT), Inches(0.48)
    t.width, t.height = Inches(11.30), Inches(0.51)
    tf = t.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.clear()
    add_para(tf, title, size, True, DEEP_BLUE, first=True, line_spacing=0.95)


def set_footer(slide, number: int, footer_text: str) -> None:
    for ph in slide.placeholders:
        ptype = ph.placeholder_format.type
        if ptype == PP_PLACEHOLDER.FOOTER:
            ph.text = footer_text
            for p in ph.text_frame.paragraphs:
                p.alignment = PP_ALIGN.CENTER
                p.space_before = Pt(0)
                p.space_after = Pt(0)
                for r in p.runs:
                    fmt_run(r, FOOTNOTE_SIZE, False, BLACK)
        elif ptype == PP_PLACEHOLDER.SLIDE_NUMBER:
            ph.text = str(number)
            for p in ph.text_frame.paragraphs:
                p.alignment = PP_ALIGN.RIGHT
                p.space_before = Pt(0)
                p.space_after = Pt(0)
                for r in p.runs:
                    fmt_run(r, FOOTNOTE_SIZE, False, BLACK)


def add_notes(slide, text: str) -> None:
    if text:
        slide.notes_slide.notes_text_frame.text = text.strip()


def kicker(slide, text: str) -> None:
    shp = rounded(slide, LEFT, KICKER_Y, 12.37, KICKER_HEIGHT, MID_BLUE, inset=0.30)
    tf = shp.text_frame
    tf.clear()
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    add_para(tf, text, KICKER_SIZE, True, WHITE, first=True,
             align=PP_ALIGN.CENTER, line_spacing=1.0)
    # Send the filled band behind any content that reaches it.
    element = shp._element
    tree = element.getparent()
    tree.remove(element)
    tree.insert(2, element)


def footnote(slide, text: str, has_kicker: bool = False) -> None:
    y = 6.10 if has_kicker else 6.45
    textbox(slide, LEFT, y, 12.37, 0.24, text, FOOTNOTE_SIZE, False, BLACK)
