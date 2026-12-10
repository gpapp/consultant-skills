"""Build gallery.html and per-category contact sheets for an extracted icon library.

Usage:
  python build_icon_gallery.py --icons "<templates>/assets/<icon-pack>"
"""
from __future__ import annotations

import argparse
import collections
import csv
import html
import os
import re

from PIL import Image, ImageDraw


def cat_id(name: str) -> str:
    s = name.strip().lower().replace("&", "and").replace("/", "-")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def build_gallery(icons_dir: str) -> None:
    index_path = os.path.join(icons_dir, "index.csv")
    rows = list(csv.DictReader(open(index_path, encoding="utf-8", newline="")))
    by_cat: "collections.OrderedDict[str, list[dict]]" = collections.OrderedDict()
    for row in rows:
        by_cat.setdefault(row["category"], []).append(row)

    parts = ["""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>Icon library</title>
<style>
:root{color-scheme:dark}
body{margin:0;background:#111;color:#eee;font:14px/1.45 Calibri,Arial,sans-serif}
header{padding:28px 32px 8px}
h1{margin:0 0 6px;font-size:22px;letter-spacing:.02em}
p.sub{margin:0;color:#9aa}
nav{padding:14px 32px;border-bottom:1px solid #262626;position:sticky;top:0;background:#111;z-index:2}
nav a{color:#7BA8FF;text-decoration:none;margin-right:14px;font-size:13px}
input{background:#1b1b1b;border:1px solid #333;color:#eee;padding:8px 12px;border-radius:6px;width:260px;margin-left:12px}
section{padding:26px 32px}
h2{font-size:16px;margin:0 0 2px;color:#00F6FF;text-transform:uppercase;letter-spacing:.08em}
.meta{color:#888;font-size:12px;margin-bottom:16px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(104px,1fr));gap:10px}
figure{margin:0;background:#1a1a1a;border:1px solid #262626;border-radius:8px;padding:10px 6px 6px;text-align:center}
figure img{width:52px;height:52px;object-fit:contain;display:block;margin:0 auto 8px}
figcaption{font-size:10px;color:#999;word-break:break-all;font-family:Consolas,monospace}
.hide{display:none}
</style></head><body>
<header>
<h1>Icon library</h1>
<p class="sub">Every icon is an SVG (editable) with a PNG fallback. File name = <code>NN_colour</code> — the same <code>NN</code> across colours is the same drawing.</p>
</header>
<nav>"""]
    for cat in by_cat:
        parts.append(f'<a href="#{cat_id(cat)}">{html.escape(cat)}</a>')
    parts.append('<input id="q" placeholder="Filter icons by name..."></nav>')

    for cat, items in by_cat.items():
        groups = len({r["asset"].split("_")[0] for r in items})
        parts.append(
            f'<section id="{cat_id(cat)}"><h2>{html.escape(cat)}</h2>'
            f'<div class="meta">{len(items)} files &middot; {groups} glyphs</div><div class="grid">'
        )
        for r in items:
            stem = r["asset"]
            parts.append(
                f'<figure data-name="{html.escape(stem.lower())}">'
                f'<img src="{html.escape(cat_id(cat))}/{html.escape(stem)}.png" alt="{html.escape(stem)}" loading="lazy">'
                f'<figcaption>{html.escape(stem)}</figcaption></figure>'
            )
        parts.append("</div></section>")

    parts.append("""<script>
const q=document.getElementById('q');
q.addEventListener('input',()=>{const v=q.value.toLowerCase();
 for(const f of document.querySelectorAll('figure')){f.classList.toggle('hide',v&&!f.dataset.name.includes(v));}});
</script></body></html>""")
    with open(os.path.join(icons_dir, "gallery.html"), "w", encoding="utf-8") as fh:
        fh.write("".join(parts))

    sheets_dir = os.path.join(icons_dir, "_contact-sheets")
    os.makedirs(sheets_dir, exist_ok=True)
    for cat, items in by_cat.items():
        make_sheet(icons_dir, sheets_dir, cat, items)
    print(f"gallery + {len(by_cat)} contact sheets -> {icons_dir}")


def make_sheet(icons_dir: str, sheets_dir: str, cat: str, items: list[dict], cols: int = 10, cell: int = 110) -> None:
    valid = []
    for item in items:
        p = os.path.join(icons_dir, cat_id(cat), item["asset"] + ".png")
        if os.path.exists(p):
            valid.append((item["asset"], p))
    if not valid:
        return
    rows_n = (len(valid) + cols - 1) // cols
    width, height = cols * cell, rows_n * (cell + 16) + 26
    sheet = Image.new("RGB", (width, height), (17, 17, 17))
    draw = ImageDraw.Draw(sheet)
    draw.text((6, 6), f"{cat}  ({len(valid)} files)", fill=(0, 246, 255))
    for i, (stem, path) in enumerate(valid):
        x, y = (i % cols) * cell, 26 + (i // cols) * (cell + 16)
        im = Image.open(path).convert("RGBA")
        im.thumbnail((cell - 16, cell - 16))
        bg = Image.new("RGBA", (cell - 16, cell - 16), (30, 30, 30, 255))
        bg.alpha_composite(im, ((cell - 16 - im.width) // 2, (cell - 16 - im.height) // 2))
        sheet.paste(bg.convert("RGB"), (x + 8, y))
        draw.text((x + 8, y + cell - 14), stem[:18], fill=(150, 150, 150))
    sheet.save(os.path.join(sheets_dir, cat_id(cat) + ".png"))


def main() -> None:
    ap = argparse.ArgumentParser(description="Build gallery.html + contact sheets for an icon library")
    ap.add_argument("--icons", required=True, help="icon library folder (contains index.csv)")
    args = ap.parse_args()
    build_gallery(args.icons)


if __name__ == "__main__":
    main()
