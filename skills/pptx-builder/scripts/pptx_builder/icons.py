"""Icon registry, asset lookup, colour substitution and font probing.

One vocabulary, four mechanisms
-------------------------------
``icon: check`` names a **concept**, never a picture.  The builder resolves a
concept in this order:

1. **SVG asset** (``graphic: svg``) — vector from the MIT-licensed Fluent UI
   System Icons set, recoloured to a palette token at build time, embedded as a
   real ``svgBlip`` with a raster fallback.  Portable to any PowerPoint,
   including Mac and the web.  Requires ``scripts/fetch_fluent_icons.py`` to
   have been run once.
2. **Template line-art PNG** (the default, unchanged) — see ``icons.md``.
3. **Glyph chip** (``graphic: glyph``) — a character from Segoe Fluent Icons or
   Segoe MDL2 Assets on a rounded plate.  Windows only: neither font ships with
   Office for Mac, and a deck opened there shows tofu.
4. **Bare ``MSO_SHAPE``** — last resort, kept so older decks still build.

Why codepoints are stored per family
------------------------------------
The two glyph fonts share the Private Use Area but not the drawing.  Every one
of the twenty-eight codepoints compared for this skill renders a different
picture in the two families, and two change meaning outright: ``E816`` is a
diamond-arrow in Fluent and a map pin in MDL2, and ``E8C0`` is a window in
Fluent and a calendar grid in MDL2.  A codepoint is therefore never inherited
across families; each entry states its own, and an entry may give one family
only.

The drawing that *is* guaranteed comes from the SVG library, which is why SVG
is the portable choice and glyphs are the local one.
"""
from __future__ import annotations

import re
import struct
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

# Glyph fonts.  The TTF names are the shipped Windows files; probing reads the
# font's own cmap so an absent codepoint is caught before PowerPoint shows a
# blank box.
GLYPH_FAMILIES: dict[str, dict[str, str]] = {
    "fluent": {"font": "Segoe Fluent Icons", "file": "SegoeIcons.ttf"},
    "mdl2": {"font": "Segoe MDL2 Assets", "file": "segmdl2.ttf"},
}
DEFAULT_FAMILY = "fluent"
GLYPH_FAMILY_NAMES = tuple(GLYPH_FAMILIES)

# Content type PowerPoint expects for the vector part of an svgBlip.
SVG_CONTENT_TYPE = "image/svg+xml"


@dataclass(frozen=True)
class Icon:
    """One concept: its vector asset and its glyph in each font family."""

    concept: str
    svg: str | None = None
    fluent: int | None = None
    mdl2: int | None = None
    aliases: tuple[str, ...] = field(default_factory=tuple)

    def codepoint(self, family: str) -> int | None:
        return {"fluent": self.fluent, "mdl2": self.mdl2}.get(family)

    def glyph(self, family: str) -> str | None:
        cp = self.codepoint(family)
        return chr(cp) if cp else None


# The starter set.  Glyph codepoints were read from the shipped fonts and
# compared side by side; where the two families disagree on the drawing the
# concept keeps both codepoints but is documented as such, and where the meaning
# itself drifts the codepoint is omitted for that family rather than reused.
ICONS: tuple[Icon, ...] = (
    Icon("check", "checkmark", 0xE73E, 0xE73E),
    Icon("warning", "warning", 0xE7BA, 0xE7BA, ("risk", "gap")),
    Icon("document", "document", 0xE8A5, 0xE8A5, ("file", "deliverable")),
    Icon("person", "person", 0xE77B, 0xE77B),
    Icon("people", "people", 0xE716, 0xE716, ("authority", "team", "stakeholder")),
    Icon("lock", "lock_closed", 0xE72E, 0xE72E, ("control", "no")),
    Icon("calendar", "calendar_ltr", 0xE787, 0xE787, ("schedule", "date")),
    Icon("settings", "settings", 0xE713, 0xE713, ("process", "gear", "sync")),
    Icon("filter", "filter", 0xE71C, 0xE71C, ("triage", "tier")),
    Icon("compare", "arrow_sort", 0xE8CB, 0xE8CB, ("baseline", "measure")),
    Icon("intake", "arrow_import", 0xE8B5, 0xE8B5, ("request", "input")),
    Icon("release", "arrow_export", 0xE898, 0xE898, ("output", "publish")),
    Icon("record", "document_text", 0xE77C, 0xE77C, ("evidence", "log")),
    Icon("checklist", "task_list_square_ltr", 0xE9D5, 0xE9D5, ("criteria", "review")),
    Icon("playbook", "book_open", 0xE8F1, 0xE8F1, ("guide", "method")),
    Icon("template", "slide_layout", 0xE7C3, 0xE7C3, ("pattern", "standard")),
    Icon("agent", "bot", 0xE99A, 0xE99A, ("ai", "automation")),
    Icon("cycle", "arrow_sync", 0xE9F3, 0xE9F3, ("loop", "iteration")),
    Icon("shield", "shield", 0xEA18, 0xEA18, ("governance", "assurance")),
    Icon("value", "money", 0xE8C7, 0xE8C7, ("benefit", "cost", "sizing")),
    Icon("persona", "contact_card", 0xE8D4, 0xE8D4, ("role", "profile")),
    Icon("feedback", "chat_multiple", 0xED15, 0xED15, ("review", "comment")),
    Icon("toolbox", "toolbox", 0xEC7A, 0xEC7A, ("tooling", "capability")),
    Icon("repair", "wrench", 0xE90F, 0xE90F, ("fix", "remediate")),
    Icon("switch", "arrow_swap", 0xE8AB, 0xE8AB, ("exchange", "handover")),
    Icon("devices", "desktop", 0xE975, 0xE975, ("platform", "system")),
    Icon("target", "target", None, None, ("aim", "objective")),
    Icon("rocket", "rocket", None, None, ("launch", "pilot")),
    Icon("globe", "globe", None, None, ("market", "external")),
    Icon("star", "star", None, None, ("priority", "north-star")),
    Icon("flag", "flag", None, None, ("milestone", "marker")),
    Icon("link", "link", None, None, ("connection", "interface")),
    Icon("box", "box", None, None, ("package", "delivery")),
)

BY_CONCEPT: dict[str, Icon] = {}
for _icon in ICONS:
    BY_CONCEPT[_icon.concept] = _icon
    for _alias in _icon.aliases:
        BY_CONCEPT.setdefault(_alias, _icon)


def resolve(concept: object) -> Icon | None:
    """Look up a concept or one of its aliases; ``None`` when unknown."""
    key = str(concept or "").strip().lower().replace(" ", "-")
    return BY_CONCEPT.get(key)


def is_concept(concept: object) -> bool:
    return resolve(concept) is not None


def concepts() -> list[str]:
    return sorted(i.concept for i in ICONS)


# --------------------------------------------------------------------------
# Asset lookup
# --------------------------------------------------------------------------

def workspace_root(start: Path | None = None) -> Path | None:
    """Walk up from this package until a ``10 Templates`` folder appears."""
    here = (start or Path(__file__).resolve().parent)
    for parent in [here, *here.parents]:
        if (parent / "10 Templates").is_dir():
            return parent
    return None


SKILL_ICON_DIR = Path(__file__).resolve().parents[2] / "assets" / "icons-svg"
WORKSPACE_ICON_SUBDIR = Path("10 Templates") / "assets" / "icons-svg"


def svg_dirs() -> list[Path]:
    """Search order for SVG assets: workspace first, then the skill's own set."""
    dirs: list[Path] = []
    root = workspace_root()
    if root is not None:
        dirs.append(root / WORKSPACE_ICON_SUBDIR)
    dirs.append(SKILL_ICON_DIR)
    return dirs


def svg_asset(concept: object) -> Path | None:
    """Resolve a concept to an SVG file, searching every known directory."""
    icon = resolve(concept)
    names = [icon.svg] if icon and icon.svg else [str(concept or "").strip().lower()]
    for name in names:
        if not name:
            continue
        for folder in svg_dirs():
            for candidate in (folder / f"{name}.svg", folder / f"ic_fluent_{name}_24_regular.svg"):
                if candidate.is_file():
                    return candidate
    return None


def svg_markup(concept: object, colour: str | None = None) -> bytes | None:
    """Return the icon's SVG source with its fills set to ``colour``.

    Fluent assets ship with a hard-coded ``#212121``; substituting the palette
    token's hex at build time is what makes one asset usable on a light card and
    a dark band.  ``colour`` is a six-digit hex string without ``#``.
    """
    path = svg_asset(concept)
    if path is None:
        return None
    text = path.read_text(encoding="utf-8")
    if colour:
        hex_value = colour.lstrip("#")
        text = re.sub(
            r'(fill|stroke)="(#[0-9A-Fa-f]{3,8}|currentColor|none)"',
            lambda m: f'{m.group(1)}="{m.group(2) if m.group(2) == "none" else "#" + hex_value}"',
            text,
        )
    return text.encode("utf-8")


# --------------------------------------------------------------------------
# Font probing
# --------------------------------------------------------------------------

def family_font(family: str) -> str:
    """The PowerPoint typeface name for a family key."""
    try:
        return GLYPH_FAMILIES[family]["font"]
    except KeyError:
        raise ValueError(
            f"unknown glyph family '{family}' (choose from {', '.join(GLYPH_FAMILY_NAMES)})"
        ) from None


def font_path(family: str) -> Path | None:
    """Locate the installed TTF for a family, if this machine has it."""
    try:
        filename = GLYPH_FAMILIES[family]["file"]
    except KeyError:
        return None
    roots = [Path(r"C:\Windows\Fonts")]
    local = Path.home() / "AppData" / "Local" / "Microsoft" / "Windows" / "Fonts"
    roots.append(local)
    for root in roots:
        candidate = root / filename
        if candidate.is_file():
            return candidate
    return None


@lru_cache(maxsize=8)
def _codepoints(path_str: str) -> frozenset[int]:
    """Read a TTF's cmap and return every mapped codepoint."""
    data = Path(path_str).read_bytes()
    num_tables = struct.unpack(">H", data[4:6])[0]
    cmap_offset = None
    for i in range(num_tables):
        rec = 12 + i * 16
        tag = data[rec:rec + 4]
        if tag == b"cmap":
            cmap_offset = struct.unpack(">I", data[rec + 8:rec + 12])[0]
            break
    if cmap_offset is None:
        return frozenset()

    count = struct.unpack(">H", data[cmap_offset + 2:cmap_offset + 4])[0]
    subtables: dict[tuple[int, int], int] = {}
    for i in range(count):
        rec = cmap_offset + 4 + i * 8
        platform, encoding = struct.unpack(">HH", data[rec:rec + 4])
        offset = struct.unpack(">I", data[rec + 4:rec + 8])[0]
        subtables[(platform, encoding)] = cmap_offset + offset

    # Prefer a full-Unicode subtable (format 12) and fall back to the BMP
    # (format 4).  Windows symbol fonts often publish only (3, 1), which is
    # plain format 4, so every encoding must be looked at rather than a
    # hard-coded pair.
    preferred = [(3, 10), (0, 6), (0, 4), (3, 1), (0, 3), (0, 2), (0, 1), (0, 0)]
    order = ([k for k in preferred if k in subtables]
             + [k for k in subtables if k not in preferred])

    points: set[int] = set()
    for key in order:
        offset = subtables[key]
        if struct.unpack(">H", data[offset:offset + 2])[0] != 12:
            continue
        groups = struct.unpack(">I", data[offset + 12:offset + 16])[0]
        pos = offset + 16
        for _ in range(groups):
            start, end, _gid = struct.unpack(">III", data[pos:pos + 12])
            points.update(range(start, end + 1))
            pos += 12
        if points:
            return frozenset(points)

    for key in order:
        offset = subtables[key]
        if struct.unpack(">H", data[offset:offset + 2])[0] != 4:
            continue
        seg_x2 = struct.unpack(">H", data[offset + 6:offset + 8])[0]
        seg = seg_x2 // 2
        ends = offset + 14
        starts = ends + seg_x2 + 2
        for i in range(seg):
            end = struct.unpack(">H", data[ends + i * 2:ends + i * 2 + 2])[0]
            start = struct.unpack(">H", data[starts + i * 2:starts + i * 2 + 2])[0]
            if start != 0xFFFF:
                points.update(range(start, end + 1))
        if points:
            return frozenset(points)
    return frozenset(points)


def has_codepoint(family: str, codepoint: int | None) -> bool | None:
    """Is this codepoint in the installed font?  ``None`` if the font is absent."""
    path = font_path(family)
    if path is None or not codepoint:
        return None
    return codepoint in _codepoints(str(path))


def installed_families() -> dict[str, bool]:
    return {family: font_path(family) is not None for family in GLYPH_FAMILY_NAMES}
