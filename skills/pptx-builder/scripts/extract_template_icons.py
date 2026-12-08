"""Extract named line-art icons from the template's icon pages (57-62).

The template ships a built-in icon library on slides 57-62.  Each icon is a
``<p:pic>`` carrying both a PNG and an SVG, with a generic shape name, so an
icon can only be identified reliably by its position in the 10x6 grid.

This script resolves the desired icons by (set, zero-based row-major index),
reads the PNG out of the .potx package, and writes semantic filenames into the
template assets folder (10 Templates/assets/icons).  It is rerunnable and needs
no manual steps.

Usage (from anywhere)::

    python .agents/skills/pptx-builder/scripts/extract_template_icons.py
    python .../extract_template_icons.py --out "path/to/assets/icons"
"""
from __future__ import annotations

import argparse
import zipfile
from pathlib import Path

from lxml import etree

NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}
R_EMBED = "{%s}embed" % NS["r"]

# name -> (set id, zero-based row-major index on that set's page)
ICON_MAP: dict[str, tuple[str, int]] = {
    "person": ("A", 0), "handshake": ("A", 5), "briefcase": ("A", 7),
    "building": ("A", 17), "globe": ("A", 15), "flag": ("A", 19),
    "archive-box": ("A", 21), "link": ("A", 24), "star": ("A", 25),
    "gear": ("A", 26), "magnifier": ("A", 27), "list-search": ("A", 28),
    "eye": ("A", 31), "shield-lock": ("A", 33), "puzzle": ("A", 36),
    "documents": ("A", 37), "shield": ("A", 38), "trending-up": ("A", 39),
    "servers": ("A", 41), "people": ("A", 51), "document": ("A", 53),
    "coin-stack": ("B", 23),
}
SETS = {
    "A": "ppt/slides/slide57.xml",  # 60 icons, Deep Blue
    "B": "ppt/slides/slide58.xml",  # 57 icons, Deep Blue
}
# White glyph variants (same grid positions) for dark-blue backplate cards.
WHITE_SETS = {
    "A": "ppt/slides/slide61.xml",
    "B": "ppt/slides/slide62.xml",
}
TEMPLATE_NAME = "template.potx"  # the template filename in 10 Templates/


def find_workspace_root(start: Path) -> Path:
    """Walk up until the folder containing `10 Templates` is found."""
    for candidate in (start, *start.parents):
        if (candidate / "10 Templates").is_dir():
            return candidate
    raise SystemExit("Could not locate workspace root (no '10 Templates' folder found above %s)" % start)


def ordered_pics(z: zipfile.ZipFile, slide_part: str) -> list[str]:
    """Return media filenames for all icon <p:pic> elements, in row-major order."""
    root = etree.fromstring(z.read(slide_part))
    rel_part = slide_part.replace("slides/", "slides/_rels/") + ".rels"
    rels = etree.fromstring(z.read(rel_part))
    relmap = {r.get("Id"): r.get("Target") for r in rels}
    pics = []
    for pic in root.findall(".//p:pic", NS):
        off = pic.find("p:spPr/a:xfrm/a:off", NS)
        blip = pic.find("p:blipFill/a:blip", NS)
        if off is None or blip is None:
            continue
        target = relmap.get(blip.get(R_EMBED), "")
        pics.append((int(off.get("y")), int(off.get("x")), target.split("/")[-1]))
    pics.sort()
    return [p[2] for p in pics]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out", type=Path, default=None,
        help="Destination folder for the PNG icons "
             "(default: <workspace>/10 Templates/assets/icons)",
    )
    args = parser.parse_args()

    workspace = find_workspace_root(Path(__file__).resolve().parent)
    potx = workspace / "10 Templates" / TEMPLATE_NAME
    if not potx.exists():
        raise SystemExit("Template not found: %s" % potx)

    out = args.out or (workspace / "10 Templates" / "assets" / "icons")
    out.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(potx) as z:
        ordered = {s: ordered_pics(z, p) for s, p in SETS.items()}
        white = {s: ordered_pics(z, p) for s, p in WHITE_SETS.items()}
        for name, (set_id, idx) in ICON_MAP.items():
            parts = ordered[set_id]
            if idx >= len(parts):
                raise SystemExit("Icon index %d out of range for set %s (%s)" % (idx, set_id, name))
            data = z.read("ppt/media/" + parts[idx])
            (out / ("%s.png" % name)).write_bytes(data)
            print("  %-16s <- %s [%s %d]" % (name + ".png", parts[idx], set_id, idx))
            # White variant for use on dark-blue circular backplates.
            wparts = white[set_id]
            if idx < len(wparts):
                wdata = z.read("ppt/media/" + wparts[idx])
                (out / ("%s-white.png" % name)).write_bytes(wdata)
                print("  %-16s <- %s [%s %d]" % (name + "-white.png", wparts[idx], set_id, idx))

    print("Wrote %d icons (+ white variants) to %s" % (len(ICON_MAP), out))


if __name__ == "__main__":
    main()
