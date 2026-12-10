"""Extract icons from an icon-deck PPTX into a browsable SVG+PNG library.

Each icon is a <p:pic> carrying a PNG blip plus an asvg:svgBlip. We keep both,
group colour variants of the same drawing (by hashing SVG path data, colour
ignored), name files <NN>_<colour>.<ext>, and write index.csv.

Usage:
  python extract_icons.py --src "<templates>/<icon-deck>.pptx" --out "<templates>/assets/<icon-pack>"
"""
from __future__ import annotations

import argparse
import collections
import colorsys
import csv
import hashlib
import io
import os
import re
import zipfile

from lxml import etree
from PIL import Image

NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
}
SVG_TAG = "{http://schemas.microsoft.com/office/drawing/2016/SVG/main}svgBlip"
RID_EMBED = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed"
RID_ID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"


def slugify(s: str) -> str:
    s = s.strip().lower().replace("&", "and").replace("/", "-")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "uncategorised"


def bucket(colour: tuple[int, int, int]) -> str:
    r, g, b = [v / 255 for v in colour]
    h, lightness, s = colorsys.rgb_to_hls(r, g, b)
    deg = h * 360
    if lightness > 0.93 and s < 0.15:
        return "white"
    if lightness < 0.10:
        return "black"
    if s < 0.10:
        return "grey"
    if 165 <= deg <= 200:
        return "cyan"
    if 200 < deg <= 250:
        return "blue"
    if 250 < deg <= 300:
        return "violet"
    if 90 <= deg < 165:
        return "mint"
    return "multi"


def analyse_colour(png_bytes: bytes) -> tuple[str, str, int]:
    try:
        im = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
        px = [p for p in im.getdata() if p[3] > 180]
        if not px:
            return "empty", "", 0
        n = len(px)
        mean = tuple(sum(p[i] for p in px) // n for i in range(3))
        quant = {(p[0] // 24, p[1] // 24, p[2] // 24) for p in px}
        return bucket(mean), "%02x%02x%02x" % mean, len(quant)
    except Exception:
        return "unknown", "", 0


def svg_geometry(svg_bytes: bytes) -> str | None:
    try:
        root = etree.fromstring(svg_bytes)
    except Exception:
        return None
    ds = [el.get("d") for el in root.iter() if el.get("d")]
    if not ds:
        return None
    return hashlib.sha1("|".join(ds).encode()).hexdigest()[:10]


def cluster(vals: list[int], tol: int = 60000) -> list[int]:
    groups: list[list[int]] = []
    for v in sorted(vals):
        if groups and v - groups[-1][-1] <= tol:
            groups[-1].append(v)
        else:
            groups.append([v])
    return [sum(g) // len(g) for g in groups]


def extract(src: str, out: str) -> None:
    with zipfile.ZipFile(src) as z:
        pres = etree.fromstring(z.read("ppt/presentation.xml"))
        prels = etree.fromstring(z.read("ppt/_rels/presentation.xml.rels"))
        relmap = {r.get("Id"): r.get("Target") for r in prels}
        sld_ids = pres.findall(".//p:sldIdLst/p:sldId", NS)

        emf_refs: dict[str, set[str]] = collections.defaultdict(set)
        for name in z.namelist():
            if not name.endswith(".rels"):
                continue
            try:
                root = etree.fromstring(z.read(name))
            except Exception:
                continue
            for rel in root:
                target = rel.get("Target") or ""
                if target.lower().endswith(".emf"):
                    emf_refs[target.split("/")[-1]].add(name.replace("_rels/", "").replace(".rels", ""))

        cat: str | None = None
        entries: list[dict] = []
        seen: set[tuple[str, str]] = set()
        for i, sid in enumerate(sld_ids, 1):
            target = relmap[sid.get(RID_ID)].split("/")[-1]
            sroot = etree.fromstring(z.read("ppt/slides/" + target))
            srels = etree.fromstring(z.read("ppt/slides/_rels/" + target + ".rels"))
            srel = {r.get("Id"): r.get("Target") for r in srels}
            texts = [t.text.strip() for t in sroot.findall(".//a:t", NS) if t.text and t.text.strip()]
            if texts and len(texts[0]) <= 40:
                cat = texts[0]
            category = "Objects" if cat == "Object" else (cat or "Uncategorised")
            pics = []
            for pic in sroot.findall(".//p:pic", NS):
                blip = pic.find(".//a:blip", NS)
                if blip is None:
                    continue
                off = pic.find("p:spPr/a:xfrm/a:off", NS)
                ext_el = pic.find("p:spPr/a:xfrm/a:ext", NS)
                png_part = srel.get(blip.get(RID_EMBED))
                svg_el = blip.find(".//" + SVG_TAG)
                svg_part = srel.get(svg_el.get(RID_EMBED)) if svg_el is not None else None
                pics.append({
                    "x": int(off.get("x")) if off is not None else 0,
                    "y": int(off.get("y")) if off is not None else 0,
                    "cx": int(ext_el.get("cx")) if ext_el is not None else 0,
                    "cy": int(ext_el.get("cy")) if ext_el is not None else 0,
                    "png": png_part.split("/")[-1] if png_part else None,
                    "svg": svg_part.split("/")[-1] if svg_part else None,
                })
            row_centers = cluster([e["y"] for e in pics])
            col_centers = cluster([e["x"] for e in pics])
            for e in pics:
                e["row"] = (min(range(len(row_centers)), key=lambda k: abs(row_centers[k] - e["y"])) + 1) if row_centers else 1
                e["col"] = (min(range(len(col_centers)), key=lambda k: abs(col_centers[k] - e["x"])) + 1) if col_centers else 1
            for e in pics:
                png_b = z.read("ppt/media/" + e["png"]) if e["png"] else b""
                svg_b = z.read("ppt/media/" + e["svg"]) if e["svg"] else b""
                key = (category, hashlib.sha1(png_b).hexdigest())
                if key in seen:
                    continue
                seen.add(key)
                bkt, hexc, spread = analyse_colour(png_b) if png_b else ("unknown", "", 0)
                entries.append({
                    "category": category, "slide": i, "row": e["row"], "col": e["col"],
                    "x": e["x"], "y": e["y"], "cx": e["cx"], "cy": e["cy"],
                    "png": e["png"], "svg": e["svg"],
                    "png_sha": hashlib.sha1(png_b).hexdigest(),
                    "geom": svg_geometry(svg_b) if svg_b else None,
                    "bucket": bkt, "hex": hexc, "spread": spread,
                    "png_bytes": png_b, "svg_bytes": svg_b,
                })

        # write EMFs
        emf_dir = os.path.join(out, "emf")
        os.makedirs(emf_dir, exist_ok=True)
        emf_rows = []
        for name in sorted(n for n in z.namelist() if n.startswith("ppt/media/") and n.lower().endswith(".emf")):
            base = name.split("/")[-1]
            with open(os.path.join(emf_dir, base), "wb") as fh:
                fh.write(z.read(name))
            emf_rows.append([base, "; ".join(sorted(emf_refs.get(base, [])))])

    by_cat: "collections.OrderedDict[str, list[dict]]" = collections.OrderedDict()
    for e in entries:
        by_cat.setdefault(e["category"], []).append(e)

    os.makedirs(out, exist_ok=True)
    rows: list[list[object]] = []
    for category, items in by_cat.items():
        folder = os.path.join(out, slugify(category))
        os.makedirs(folder, exist_ok=True)
        groups: "collections.OrderedDict[str, list[dict]]" = collections.OrderedDict()
        for e in items:
            groups.setdefault(e["geom"] or e["png_sha"], []).append(e)
        used: set[str] = set()
        for gi, (_gkey, variants) in enumerate(groups.items(), 1):
            for v in variants:
                base = f"{gi:02d}_{v['bucket']}"
                n = 2
                while base in used:
                    base = f"{gi:02d}_{v['bucket']}{n}"
                    n += 1
                used.add(base)
                if v["png_bytes"]:
                    with open(os.path.join(folder, base + ".png"), "wb") as fh:
                        fh.write(v["png_bytes"])
                if v["svg_bytes"]:
                    with open(os.path.join(folder, base + ".svg"), "wb") as fh:
                        fh.write(v["svg_bytes"])
                rows.append([category, base, v["slide"], v["row"], v["col"],
                             round(v["x"] / 914400, 2), round(v["y"] / 914400, 2),
                             round(v["cx"] / 914400, 2), round(v["cy"] / 914400, 2),
                             v["bucket"], v["hex"], v["spread"],
                             "svg+png" if v["png_bytes"] and v["svg_bytes"] else ("png" if v["png_bytes"] else "svg")])
        keep = {r[1] for r in rows if r[0] == category}
        for f in os.listdir(folder):
            stem, ext = os.path.splitext(f)
            if ext.lower() in (".png", ".svg") and stem not in keep:
                os.remove(os.path.join(folder, f))

    with open(os.path.join(out, "index.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["category", "asset", "source_slide", "grid_row", "grid_col",
                    "x_in", "y_in", "w_in", "h_in", "colour", "mean_hex", "colour_spread", "formats"])
        w.writerows(rows)
    with open(os.path.join(out, "emf", "index.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["file", "referenced_from"])
        w.writerows(emf_rows)

    total_glyphs = sum(len({e["geom"] or e["png_sha"] for e in items}) for items in by_cat.values())
    print(f"extracted {len(rows)} files, {total_glyphs} distinct drawings, {len(by_cat)} categories -> {out}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Extract icon-deck PPTX to SVG+PNG library")
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    extract(args.src, args.out)


if __name__ == "__main__":
    main()
