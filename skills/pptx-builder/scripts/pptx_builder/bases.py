"""Base layout resolution for declarative slides.

A declarative slide starts on a template layout (base). Known aliases provide
convenient names for common layouts; any template layout can also be addressed
by exact layout name or by ``master_index.layout_index`` (e.g. ``2.10``).
"""
from __future__ import annotations

from dataclasses import dataclass

from pptx.enum.shapes import PP_PLACEHOLDER


@dataclass(frozen=True)
class Base:
    """One selectable template layout."""

    alias: str
    master: int
    layout: int
    name: str
    dark: bool
    freeform: bool
    note: str = ""


# Known aliases for common layouts. These map well to templates that follow a
# similar 4-master structure; for other templates, use layout names directly.
_KNOWN_ALIASES: dict[str, tuple[int, int, str, bool, bool, str]] = {
    "cover": (0, 0, "", True, False, "cover layout"),
    "chapter": (1, 0, "", True, False, "chapter/divider layout"),
    "title_only": (2, 10, "", False, True, "clean freeform base"),
    "dark_title_only": (3, 10, "", True, True, "clean freeform dark base"),
}


def _build_known_bases() -> dict[str, Base]:
    out: dict[str, Base] = {}
    for alias, (master, layout, name, dark, freeform, note) in _KNOWN_ALIASES.items():
        out[alias] = Base(alias, master, layout, name, dark, freeform, note)
    # Common content aliases
    content = [
        (0, "toc"), (1, "toc_2"), (2, "content_1col"), (3, "content_2col"),
        (4, "content_3col"), (5, "content_4col"), (6, "two_col_blue"),
        (7, "two_col_blue_hdr"), (8, "content_2_3"), (9, "content_3_2"),
        (10, "title_only"), (11, "disclaimer"), (12, "disclaimer_alt"),
    ]
    dark_content = [
        (0, "dark_toc"), (1, "dark_toc_2"), (2, "dark_1col"), (3, "dark_2col"),
        (4, "dark_3col"), (5, "dark_4col"), (6, "dark_two_col_blue"),
        (7, "dark_two_col_blue_hdr"), (8, "dark_2_3"), (9, "dark_3_2"),
        (10, "dark_title_only"), (11, "dark_disclaimer"),
    ]
    for idx, alias in content:
        if alias not in out:
            out[alias] = Base(alias, 2, idx, "", False, alias == "title_only",
                              "content layout")
    for idx, alias in dark_content:
        if alias not in out:
            out[alias] = Base(alias, 3, idx, "", True, alias == "dark_title_only",
                              "dark content layout")
    for i in range(1, 7):
        out.setdefault(f"cover_{i}", Base(f"cover_{i}", 0, i, "", True, False, "cover layout"))
        out.setdefault(f"chapter_{i}", Base(f"chapter_{i}", 1, i, "", True, False, "chapter layout"))
    return out


BASES: dict[str, Base] = _build_known_bases()


def base_names() -> list[str]:
    return list(BASES)


def _find_layout_by_name(prs, name: str):
    needle = str(name).strip().lower()
    for mi, master in enumerate(prs.slide_masters):
        for li, layout in enumerate(master.slide_layouts):
            if layout.name.strip().lower() == needle:
                return layout, mi, li
    return None, -1, -1


def _is_dark_layout(layout) -> bool:
    try:
        bg = layout.background.fill
        if bg.type is not None:
            fg = bg.fore_color
            if hasattr(fg, "rgb") and fg.rgb is not None:
                rgb = fg.rgb
                lum = (0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]) / 255
                return lum < 0.5
    except Exception:
        pass
    name = layout.name.lower()
    return "dark" in name or "cover" in name or "chapter" in name


def get(name: str, prs=None) -> Base:
    key = str(name or "title_only").strip()
    lower = key.lower()
    if lower in BASES:
        return BASES[lower]
    # master.layout numeric reference, e.g. "2.10"
    if "." in key:
        parts = key.split(".", 1)
        if len(parts) == 2 and parts[0].strip().isdigit() and parts[1].strip().isdigit():
            mi, li = int(parts[0]), int(parts[1])
            return Base(lower, mi, li, "", False, True, "direct layout reference")
    # direct layout name lookup
    if prs is not None:
        layout, mi, li = _find_layout_by_name(prs, key)
        if layout is not None:
            dark = _is_dark_layout(layout)
            freeform = "title" in layout.name.lower() and "only" in layout.name.lower()
            return Base(lower, mi, li, layout.name, dark, freeform, "resolved by layout name")
    raise ValueError(
        f"unknown base '{name}'. Use a known alias ({', '.join(base_names())}), "
        f"a layout name from the template, or master.layout index (e.g. 2.10)."
    )


def resolve(prs, name: str):
    """Return the real python-pptx slide layout for a base alias/name."""
    key = str(name or "title_only").strip()
    # Try direct name match first for arbitrary templates
    layout, _, _ = _find_layout_by_name(prs, key)
    if layout is not None:
        return layout
    base = get(key, prs)
    try:
        master = prs.slide_masters[base.master]
        return master.slide_layouts[base.layout]
    except IndexError as exc:
        # fallback: search by name
        layout, _, _ = _find_layout_by_name(prs, key)
        if layout is not None:
            return layout
        raise ValueError(f"base '{base.alias}' maps to missing layout "
                         f"{base.master}.{base.layout}") from exc


def new_slide(prs, name: str, strip_placeholders: bool = True):
    """Add a slide on a base variation.

    python-pptx clones BODY/OBJECT placeholders from the layout onto a new
    slide.  For freeform bases those placeholders are removed so primitives
    own the canvas; cover/chapter placeholders are kept and filled directly.
    """
    base = get(name, prs)
    layout = resolve(prs, name)
    slide = prs.slides.add_slide(layout)
    if strip_placeholders and base.freeform:
        for ph in list(slide.placeholders):
            if ph.placeholder_format.type != PP_PLACEHOLDER.TITLE:
                ph._element.getparent().remove(ph._element)
    return slide, base
