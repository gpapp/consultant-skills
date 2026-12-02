"""Palette, type and geometry tokens.

The template's theme minor font token (+mn-lt) keeps text aligned with the
active template font. Use the theme token rather than a hard-coded family name.
"""
from pptx.dml.color import RGBColor

# Default palette. Override by defining a palette in front matter or by
# extending PALETTE tokens in palette.py for your template.
DEEP_BLUE = RGBColor(30, 42, 120)
DARK_BLUE = RGBColor(22, 24, 78)
MID_BLUE = RGBColor(0, 105, 177)
BRIGHT_BLUE = RGBColor(52, 166, 220)
LIGHT_BLUE = RGBColor(205, 235, 252)
ICE_BLUE = RGBColor(236, 244, 252)
GREY = RGBColor(237, 241, 247)
ORANGE = RGBColor(242, 128, 17)
RED = RGBColor(231, 0, 29)
GREEN = RGBColor(37, 166, 45)
BLACK = RGBColor(0, 0, 0)
WHITE = RGBColor(255, 255, 255)

# Generic semantic aliases
PRIMARY = DEEP_BLUE
PRIMARY_DARK = DARK_BLUE
ACCENT = MID_BLUE
ACCENT_BRIGHT = BRIGHT_BLUE
SURFACE = LIGHT_BLUE
SURFACE_ALT = ICE_BLUE
NEUTRAL = GREY
WARNING = ORANGE
DANGER = RED
SUCCESS = GREEN

FONT = "+mn-lt"

# Content geometry, inches
LEFT = 0.48
CONTENT_TOP = 1.51
CONTENT_BOTTOM = 6.78
CONTENT_WIDTH = 12.37
BODY_TOP = 1.55
BODY_BOTTOM = 6.34
BODY_BOTTOM_KICKER = 6.11
TITLE_TOP = 0.48
TITLE_HEIGHT = 0.51
TITLE_SIZE = 22
SUBTITLE_SIZE = 14
CARD_TITLE_SIZE = 16
CARD_BODY_SIZE = 14
FOOTNOTE_SIZE = 8
KICKER_HEIGHT = 0.46
KICKER_Y = 6.36
KICKER_SIZE = 13.5
