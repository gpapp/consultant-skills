"""Geometry DSL for declarative slides.

A declarative element describes where it sits, not which gallery layout it is.
Lengths may be inches (numbers or ``"2.5"``/``"2.5in"``) or pixels
(``"48px"`` -> 0.5 in at the usual 96 dpi). Both the short keys used by the
original request (``posX/posY/width/height``) and the compact keys
(``x/y/w/h``) are accepted; ``box: [x, y, w, h]`` is shorthand for a fixed box.
"""
from __future__ import annotations

import re
from typing import Any

from .theme import CONTENT_WIDTH

_PX = re.compile(r"^\s*(-?\d+(?:\.\d+)?)\s*px\s*$", re.IGNORECASE)
_IN = re.compile(r"^\s*(-?\d+(?:\.\d+)?)\s*(?:in|inch|inches)?\s*$", re.IGNORECASE)
_X_KEYS = ("x", "posX", "posx", "left")
_Y_KEYS = ("y", "posY", "posy", "top")
_W_KEYS = ("w", "width")
_H_KEYS = ("h", "height")


def length(value: Any, name: str = "length") -> float:
    """Convert a length to inches. Rejects non-numeric and bare strings."""
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a length, got {value!r}")
    if isinstance(value, (int, float)):
        return float(value)
    if not isinstance(value, str):
        raise ValueError(f"{name} must be a number, px string or inch string, got {value!r}")
    m = _PX.match(value)
    if m:
        return float(m.group(1)) / 96.0
    m = _IN.match(value)
    if m:
        return float(m.group(1))
    raise ValueError(f"{name} {value!r} is not a valid length (use e.g. 2.5, '2.5in', '48px')")


def _first(data: dict[str, Any], keys: tuple[str, ...]) -> Any:
    for key in keys:
        if key in data:
            return data[key]
    return None


def box(data: dict[str, Any]) -> tuple[float, float, float, float]:
    """Resolve (x, y, w, h) in inches from a declarative element mapping."""
    if "box" in data:
        raw = data["box"]
        if not isinstance(raw, (list, tuple)) or len(raw) != 4:
            raise ValueError("box must be a 4-item list [x, y, w, h]")
        return tuple(length(v, f"box[{i}]") for i, v in enumerate(raw))  # type: ignore[return-value]

    x = _first(data, _X_KEYS)
    y = _first(data, _Y_KEYS)
    w = _first(data, _W_KEYS)
    h = _first(data, _H_KEYS)
    if x is None or y is None or w is None or h is None:
        missing = [k for k, v in (("x", x), ("y", y), ("w", w), ("h", h)) if v is None]
        raise ValueError(f"element is missing geometry: {', '.join(missing)}")
    return length(x, "x"), length(y, "y"), length(w, "w"), length(h, "h")


def within_content(x: float, y: float, w: float, h: float) -> bool:
    """True when a box stays inside the content width and slide height."""
    return w > 0 and h > 0 and x >= 0 and y >= 0 and x + w <= CONTENT_WIDTH + 0.01 and y + h <= 7.5
