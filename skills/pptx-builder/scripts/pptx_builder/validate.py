"""Validate the Markdown deck spec before building.

Two modes are supported:

* ``layout:`` -- the original named layouts (legacy, unchanged).
* ``base:`` + ``elements:`` -- declarative slides composed from real template
  masters and reusable primitives.
"""
from __future__ import annotations

from .bases import get as get_base
from . import icons as iconlib
from .elements import ELEMENTS
from .geometry import length
from .layouts import LAYOUTS
from .palette import is_token
from .parser import DeckSpec, SlideSpec
from .primitives import ICON_SHAPES, _template_icon_path

# Named geometry anchors resolved by declarative.py before rendering.
ANCHORS = {
    "LEFT", "RIGHT", "CENTER_X", "CONTENT_WIDTH",
    "BODY_TOP", "BODY_START", "BODY_HEIGHT", "BODY_BOTTOM",
    "CONTENT_BOTTOM", "TITLE_TOP", "TITLE_HEIGHT",
    "KICKER_Y", "KICKER_HEIGHT",
}
GEOM_KEYS = (
    "box", "x", "posX", "posx", "left",
    "y", "posY", "posy", "top",
    "w", "width", "h", "height",
)
COLOR_KEYS = ("color", "fill", "badge_color", "title_color", "header_fill")


def _check_text(errors: list[str], slide: SlideSpec, key: str, limit: int) -> None:
    value = slide.data.get(key)
    if value is None:
        return
    text = str(value)
    if len(text) > limit:
        errors.append(f"slide {slide.number}: {key} is {len(text)} chars (limit {limit})")


def _soft_text(warnings: list[str], number: int, where: str, value: object,
               limit: int) -> None:
    if value is None:
        return
    text = str(value)
    if len(text) > limit:
        warnings.append(f"slide {number}: {where} is {len(text)} chars (suggest <= {limit})")


def _icon_ok(value: object) -> bool:
    key = str(value or "").strip().lower()
    return (key in ICON_SHAPES or _template_icon_path(key) is not None
            or iconlib.is_concept(key) or iconlib.svg_asset(key) is not None)


def _icon_uses(slide) -> list[tuple[str, str, str]]:
    """Every icon reference on a slide as (concept, graphic, family)."""
    if slide.mode != "declarative":
        return []
    uses: list[tuple[str, str, str]] = []
    for el in slide.data.get("elements") or []:
        if not isinstance(el, dict):
            continue
        typ = str(el.get("type", el.get("element", ""))).strip().lower()
        items = [el, *[c for c in (el.get("cards") or []) if isinstance(c, dict)]]
        for item in items:
            name = item.get("icon") or (item.get("name") if typ == "icon" else None)
            if not name:
                continue
            graphic = str(item.get("graphic") or el.get("graphic") or "").strip().lower()
            family = str(item.get("family") or item.get("font") or el.get("family")
                         or el.get("font") or iconlib.DEFAULT_FAMILY).strip().lower()
            uses.append((str(name), graphic, family))
    return uses


def _validate_geometry(errors: list[str], number: int, idx: int,
                       el: dict[str, object]) -> None:
    box = el.get("box")
    values: list[object] = []
    if box is not None:
        if not isinstance(box, (list, tuple)) or len(box) != 4:
            errors.append(f"slide {number}: element {idx} box must be [x, y, w, h]")
            return
        values = list(box)
    else:
        values = [el[k] for k in GEOM_KEYS if k in el and k != "box"]
    for value in values:
        if isinstance(value, str) and value.strip() in ANCHORS:
            continue
        try:
            length(value, f"element {idx}")
        except (TypeError, ValueError) as exc:
            errors.append(f"slide {number}: element {idx} geometry: {exc}")


def _validate_colors(errors: list[str], number: int, idx: int,
                     el: dict[str, object]) -> None:
    for key in COLOR_KEYS:
        if key in el and not is_token(el[key]):
            errors.append(
                f"slide {number}: element {idx} {key} must be a palette token, "
                f"not {el[key]!r}"
            )
    bar = el.get("bar")
    if isinstance(bar, dict) and "color" in bar and not is_token(bar["color"]):
        errors.append(
            f"slide {number}: element {idx} bar.color must be a palette token"
        )


def _validate_cards(errors: list[str], warnings: list[str], number: int,
                    idx: int, el: dict[str, object], typ: str) -> None:
    items = el.get("cards") or ([] if typ == "card_grid" else [el])
    if not isinstance(items, list) or not items:
        errors.append(f"slide {number}: element {idx} {typ} needs a non-empty cards list")
        return
    cols = el.get("cols")
    if cols is not None:
        try:
            n = int(cols)
            if not 1 <= n <= 6:
                errors.append(f"slide {number}: element {idx} cols must be 1 to 6")
        except (TypeError, ValueError):
            errors.append(f"slide {number}: element {idx} cols must be an integer")
    for j, item in enumerate(items, 1):
        if not isinstance(item, dict):
            errors.append(f"slide {number}: element {idx} card {j} must be a mapping")
            continue
        title = item.get("title", el.get("title"))
        desc = item.get("description", item.get("desc",
                        el.get("description", el.get("desc"))))
        if not title:
            errors.append(f"slide {number}: element {idx} card {j} has no title")
        _soft_text(warnings, number, f"element {idx} card {j} title", title, 34)
        _soft_text(warnings, number, f"element {idx} card {j} description", desc, 190)
        icon = item.get("icon", el.get("icon"))
        if icon and not _icon_ok(icon):
            errors.append(f"slide {number}: element {idx} card {j} icon '{icon}' is not a known icon")
    if el.get("badge_color") is not None and not is_token(el["badge_color"]):
        errors.append(f"slide {number}: element {idx} badge_color must be a palette token")
    if el.get("title_color") is not None and not is_token(el["title_color"]):
        errors.append(f"slide {number}: element {idx} title_color must be a palette token")


def _validate_chain(errors: list[str], warnings: list[str], number: int,
                    idx: int, el: dict[str, object]) -> None:
    items = el.get("items") or []
    if not isinstance(items, list) or not items:
        errors.append(f"slide {number}: element {idx} chevron_with_text needs a non-empty items list")
        return
    if len(items) > 6:
        warnings.append(f"slide {number}: element {idx} has {len(items)} chevrons (6 fits best)")
    for j, item in enumerate(items, 1):
        if not isinstance(item, dict):
            errors.append(f"slide {number}: element {idx} step {j} must be a mapping")
            continue
        label = item.get("label", item.get("text"))
        if not label:
            errors.append(f"slide {number}: element {idx} step {j} has no label")
        _soft_text(warnings, number, f"element {idx} step {j} label", label, 18)
        _soft_text(warnings, number, f"element {idx} step {j} sub",
                   item.get("sub", item.get("description", item.get("desc"))), 150)


def _validate_panels(errors: list[str], warnings: list[str], number: int,
                     idx: int, el: dict[str, object]) -> None:
    panels = el.get("panels")
    if panels is None:
        panels = [el] if el.get("items") is not None else []
    if not isinstance(panels, list) or not panels:
        errors.append(f"slide {number}: element {idx} panel needs panels: or items:")
        return
    if len(panels) > 3:
        warnings.append(f"slide {number}: element {idx} has {len(panels)} panels (3 fits best)")
    for j, panel in enumerate(panels, 1):
        if not isinstance(panel, dict):
            errors.append(f"slide {number}: element {idx} panel {j} must be a mapping")
            continue
        items = panel.get("items") or []
        if not isinstance(items, list):
            errors.append(f"slide {number}: element {idx} panel {j} items must be a list")
            continue
        for k, item in enumerate(items, 1):
            if isinstance(item, dict):
                desc = item.get("description", item.get("desc"))
            else:
                desc = str(item)
            _soft_text(warnings, number, f"element {idx} panel {j} item {k}", desc, 150)
        if panel.get("badge_color") is not None and not is_token(panel["badge_color"]):
            errors.append(f"slide {number}: element {idx} panel {j} badge_color must be a palette token")


def _validate_table(errors: list[str], warnings: list[str], number: int,
                    idx: int, el: dict[str, object]) -> None:
    cols = el.get("columns") or []
    rows = el.get("rows") or []
    if not isinstance(cols, list) or not cols:
        errors.append(f"slide {number}: element {idx} table has no columns")
        return
    if not isinstance(rows, list):
        errors.append(f"slide {number}: element {idx} table rows must be a list")
        return
    for i, row in enumerate(rows, 1):
        if not isinstance(row, (list, tuple)) or len(row) != len(cols):
            errors.append(
                f"slide {number}: element {idx} table row {i} has the wrong number of cells"
            )
            continue
        for cell in row:
            _soft_text(warnings, number, f"element {idx} table row {i} cell", cell, 90)
    widths = el.get("widths") or []
    if widths and len(widths) != len(cols):
        errors.append(f"slide {number}: element {idx} table widths must match columns")
    bar = el.get("bar") or {}
    if bar:
        try:
            col = int(bar.get("column", 2))
            for i, row in enumerate(rows, 1):
                if isinstance(row, (list, tuple)):
                    float(row[col])
        except (TypeError, ValueError, IndexError):
            errors.append(f"slide {number}: element {idx} table bar value is not numeric")


def _validate_declarative(errors: list[str], warnings: list[str],
                          slide: SlideSpec) -> None:
    if "kicker" in slide.data:
        errors.append(f"slide {slide.number}: use a kicker element, not a top-level kicker:")
    if "footnote" in slide.data:
        errors.append(f"slide {slide.number}: use a footnote element, not a top-level footnote:")

    try:
        get_base(slide.base)
    except ValueError as exc:
        # Unknown aliases may be valid layout names in the target template;
        # resolve fully at build time when the template is loaded.
        base = str(slide.base or "").strip()
        if base and ("." in base or " " in base or base.lower() != base or not base.replace("_", "").isalnum()):
            warnings.append(f"slide {slide.number}: {exc} (will resolve against template)")
        else:
            # allow plausible layout-name aliases; build will validate against template
            warnings.append(f"slide {slide.number}: base '{base}' not a known alias; will resolve against template at build time")

    elements = slide.data.get("elements")
    if elements is None:
        errors.append(f"slide {slide.number}: declarative slide needs elements:")
        return
    if not isinstance(elements, list):
        errors.append(f"slide {slide.number}: elements must be a list")
        return

    for idx, el in enumerate(elements, 1):
        if not isinstance(el, dict):
            errors.append(f"slide {slide.number}: element {idx} must be a mapping")
            continue
        typ = str(el.get("type", el.get("element", ""))).strip().lower()
        if typ not in ELEMENTS:
            errors.append(
                f"slide {slide.number}: element {idx} unknown type '{typ}' "
                f"(choose from {', '.join(sorted(ELEMENTS))})"
            )
            continue

        _validate_geometry(errors, slide.number, idx, el)
        _validate_colors(errors, slide.number, idx, el)

        if typ in ("text", "textbox", "band", "kicker", "chip", "footnote"):
            if el.get("text") is None:
                errors.append(f"slide {slide.number}: element {idx} {typ} needs text:")
            limit = {"band": 120, "chip": 24, "kicker": 80, "footnote": 160}.get(typ, 400)
            _soft_text(warnings, slide.number, f"element {idx} text", el.get("text"), limit)
        elif typ == "icon":
            name = el.get("name", el.get("icon"))
            if not name:
                errors.append(f"slide {slide.number}: element {idx} icon needs name:")
            elif not _icon_ok(name):
                errors.append(f"slide {slide.number}: element {idx} icon '{name}' is not a known icon")
            _validate_icon_mechanism(errors, warnings, slide.number, idx, el)
        elif typ in ("card", "card_grid", "cards"):
            _validate_cards(errors, warnings, slide.number, idx, el, typ)
        elif typ in ("chevron_with_text", "chain"):
            _validate_chain(errors, warnings, slide.number, idx, el)
        elif typ in ("panel", "panels"):
            _validate_panels(errors, warnings, slide.number, idx, el)
        elif typ == "table":
            _validate_table(errors, warnings, slide.number, idx, el)
        # arrow has no required fields.


def _validate_icon_mechanism(errors: list[str], warnings: list[str],
                             number: int, idx: int, el: dict[str, object]) -> None:
    """Check the mechanism attributes of an icon element."""
    graphic = str(el.get("graphic", "")).strip().lower()
    if graphic not in ("", "auto", "svg", "png", "glyph"):
        errors.append(
            f"slide {number}: element {idx} graphic '{graphic}' must be svg, png or glyph"
        )
        return
    family = str(el.get("family", el.get("font", iconlib.DEFAULT_FAMILY))).strip().lower()
    if family not in iconlib.GLYPH_FAMILY_NAMES:
        errors.append(
            f"slide {number}: element {idx} family '{family}' must be one of "
            f"{', '.join(iconlib.GLYPH_FAMILY_NAMES)}"
        )
        family = iconlib.DEFAULT_FAMILY

    concept = el.get("name", el.get("icon"))
    if not concept:
        return
    if graphic == "svg":
        if iconlib.svg_asset(concept) is None:
            errors.append(
                f"slide {number}: element {idx} icon '{concept}' has no SVG asset; "
                "run scripts/fetch_fluent_icons.py, or set graphic: glyph"
            )
        return
    if graphic == "glyph" and iconlib.is_concept(concept):
        codepoint = iconlib.resolve(concept).codepoint(family)
        if codepoint is None:
            errors.append(
                f"slide {number}: element {idx} concept '{concept}' has no {family} codepoint"
            )
            return
        present = iconlib.has_codepoint(family, codepoint)
        if present is False:
            errors.append(
                f"slide {number}: element {idx} U+{codepoint:04X} is not in "
                f"{iconlib.family_font(family)}"
            )
        elif present is None:
            warnings.append(
                f"slide {number}: {iconlib.family_font(family)} is not installed here, "
                f"so '{concept}' (U+{codepoint:04X}) could not be verified"
            )


def _validate_icon_families(errors: list[str], warnings: list[str], spec: DeckSpec) -> None:
    """One icon family and one mechanism per deck, checked across all slides."""
    by_family: dict[str, set[int]] = {}
    by_graphic: dict[str, set[int]] = {}
    for slide in spec.slides:
        for name, graphic, family in _icon_uses(slide):
            if graphic:
                by_graphic.setdefault(graphic, set()).add(slide.number)
            if graphic == "glyph":
                by_family.setdefault(family, set()).add(slide.number)

    if len(by_family) > 1:
        detail = "; ".join(
            f"{fam} on slides {', '.join(str(n) for n in sorted(numbers))}"
            for fam, numbers in sorted(by_family.items())
        )
        errors.append(
            f"deck mixes glyph families ({detail}); one family per deck, because a "
            "codepoint draws differently in each"
        )
    if len(by_graphic) > 1:
        warnings.append(
            "deck mixes icon mechanisms ("
            + ", ".join(sorted(by_graphic))
            + "); the icons will not match visually across the deck"
        )


def validate(spec: DeckSpec) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    if not spec.title:
        errors.append("deck.title is required")
    if not spec.date:
        warnings.append("deck.date is empty")
    if not spec.footer:
        warnings.append("deck.footer is empty")

    modes = {slide.mode for slide in spec.slides}
    if len(modes) > 1:
        warnings.append("deck mixes legacy layout: and declarative base: slides")

    _validate_icon_families(errors, warnings, spec)

    seen_sections: list[str] = []
    for slide in spec.slides:
        sec = slide.section or "Deck"
        if not seen_sections or seen_sections[-1] != sec:
            if sec in seen_sections:
                errors.append(f"slide {slide.number}: section '{sec}' is split into non-contiguous blocks")
            seen_sections.append(sec)

        if not slide.title:
            errors.append(f"slide {slide.number}: title is required")
        _check_text(errors, slide, "title", 78)
        _check_text(errors, slide, "subtitle", 190)

        if slide.mode == "declarative":
            _validate_declarative(errors, warnings, slide)
            continue

        if slide.layout not in LAYOUTS:
            errors.append(f"slide {slide.number}: unknown layout '{slide.layout}'")
            continue

        # Guidance suggests ~70 chars; allow a little headroom so an exact
        # kicker (up to ~80) can be reproduced faithfully.
        _check_text(errors, slide, "kicker", 80)
        _check_text(errors, slide, "footnote", 160)

        layout = slide.layout
        data = slide.data
        if layout == "cards":
            items = data.get("cards") or []
            if not items:
                errors.append(f"slide {slide.number}: cards is empty")
            if int(data.get("columns", 3)) not in (2, 3, 4):
                errors.append(f"slide {slide.number}: columns must be 2, 3 or 4")
            for i, item in enumerate(items, 1):
                if not item.get("title"):
                    errors.append(f"slide {slide.number}: card {i} has no title")
                if len(str(item.get("title", ""))) > 34:
                    errors.append(f"slide {slide.number}: card {i} title is too long for one line")
                if len(str(item.get("description", ""))) > 190:
                    errors.append(f"slide {slide.number}: card {i} description is too long")
        elif layout == "two_col":
            if len(data.get("panels") or []) != 2:
                errors.append(f"slide {slide.number}: two_col needs exactly two panels")
        elif layout == "bridge":
            for side in ("left", "right"):
                if not data.get(side):
                    errors.append(f"slide {slide.number}: bridge is missing {side}")
            if len((data.get("left") or {}).get("items") or []) != 3:
                warnings.append(f"slide {slide.number}: bridge left has {len((data.get('left') or {}).get('items') or [])} items (3 fits best)")
            if len((data.get("right") or {}).get("items") or []) != 3:
                warnings.append(f"slide {slide.number}: bridge right has {len((data.get('right') or {}).get('items') or [])} items (3 fits best)")
        elif layout == "process":
            steps = data.get("steps") or []
            if not (3 <= len(steps) <= 5):
                errors.append(f"slide {slide.number}: process needs 3 to 5 steps")
            for i, step in enumerate(steps, 1):
                if len(str(step.get("label", ""))) > 18:
                    errors.append(f"slide {slide.number}: process step {i} label is too long")
                if len(str(step.get("detail", ""))) > 150:
                    errors.append(f"slide {slide.number}: process step {i} detail is too long")
        elif layout == "timeline":
            ms = data.get("milestones") or []
            if not (3 <= len(ms) <= 5):
                errors.append(f"slide {slide.number}: timeline needs 3 to 5 milestones")
            for i, item in enumerate(ms, 1):
                if len(str(item.get("label", ""))) > 28:
                    warnings.append(f"slide {slide.number}: milestone {i} label is long")
        elif layout == "table":
            cols = data.get("columns") or []
            rows = data.get("rows") or []
            if not cols:
                errors.append(f"slide {slide.number}: table has no columns")
            for i, row in enumerate(rows, 1):
                if len(row) != len(cols):
                    errors.append(f"slide {slide.number}: table row {i} has {len(row)} cells, expected {len(cols)}")
            bar = data.get("bar") or {}
            if bar:
                col = int(bar.get("column", 2))
                for i, row in enumerate(rows, 1):
                    try:
                        float(row[col])
                    except (TypeError, ValueError, IndexError):
                        errors.append(f"slide {slide.number}: table row {i} bar value is not numeric")
        elif layout == "agenda":
            if len(data.get("items") or []) > 6:
                warnings.append(f"slide {slide.number}: agenda has more than 6 rows")
        elif layout == "metrics":
            if len(data.get("metrics") or []) != 3:
                warnings.append(f"slide {slide.number}: metrics is designed for 3 items")

    return errors, warnings
