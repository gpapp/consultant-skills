"""Named palette tokens for declarative slides.

Declarative YAML uses token names (e.g. ``fill: ICE_BLUE`` or ``fill: SURFACE``),
never raw RGB or hex. Tokens resolve to the same RGB values as ``theme.py`` so
the two authoring paths render identically.
"""
from __future__ import annotations

import re

from pptx.dml.color import RGBColor

from .theme import (
    ACCENT,
    ACCENT_BRIGHT,
    BLACK,
    BRIGHT_BLUE,
    DANGER,
    DARK_BLUE,
    DEEP_BLUE,
    GREEN,
    GREY,
    ICE_BLUE,
    LIGHT_BLUE,
    MID_BLUE,
    NEUTRAL,
    ORANGE,
    PRIMARY,
    PRIMARY_DARK,
    RED,
    SUCCESS,
    SURFACE,
    SURFACE_ALT,
    WARNING,
    WHITE,
)

PALETTE: dict[str, RGBColor] = {
    # Generic semantic tokens
    "PRIMARY": PRIMARY,
    "PRIMARY_DARK": PRIMARY_DARK,
    "ACCENT": ACCENT,
    "ACCENT_BRIGHT": ACCENT_BRIGHT,
    "SURFACE": SURFACE,
    "SURFACE_ALT": SURFACE_ALT,
    "NEUTRAL": NEUTRAL,
    "WARNING": WARNING,
    "DANGER": DANGER,
    "SUCCESS": SUCCESS,
    "BLACK": BLACK,
    "WHITE": WHITE,
    # Legacy aliases
    "DEEP_BLUE": DEEP_BLUE,
    "DARK_BLUE": DARK_BLUE,
    "MID_BLUE": MID_BLUE,
    "BRIGHT_BLUE": BRIGHT_BLUE,
    "LIGHT_BLUE": LIGHT_BLUE,
    "ICE_BLUE": ICE_BLUE,
    "GREY": GREY,
    "ORANGE": ORANGE,
    "RED": RED,
    "GREEN": GREEN,
}

_HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


def token_names() -> list[str]:
    """Palette tokens in a stable order, for validation messages and docs."""
    return list(PALETTE)


def is_token(value: object) -> bool:
    return isinstance(value, str) and value.strip().upper() in PALETTE


def color(value: object, default: RGBColor | None = None) -> RGBColor:
    """Resolve a palette token to an RGBColor.

    Raw RGB/hex is deliberately rejected: declarative slides must express
    colour as a named palette token.
    """
    if value is None:
        if default is not None:
            return default
        raise ValueError("color is required; use a palette token e.g. DEEP_BLUE")
    if isinstance(value, RGBColor):
        raise ValueError("declarative colour must be a palette token, not RGBColor")
    if not isinstance(value, str):
        raise ValueError(f"color must be a palette token name, got {value!r}")
    name = value.strip().upper()
    if name in PALETTE:
        return PALETTE[name]
    if _HEX.match(value.strip()):
        raise ValueError(
            f"raw hex {value!r} is not allowed; use a palette token "
            f"({', '.join(token_names())})"
        )
    raise ValueError(
        f"unknown palette token {value!r}; expected one of {', '.join(token_names())}"
    )
