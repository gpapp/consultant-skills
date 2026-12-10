"""Build a clean template pack from a demo .pptx deck.

One pass produces the `.potx` and, optionally, the same package as an editable
slide-free `.pptx`, so the two formats cannot drift apart.

- Drops every slide (keeps masters, layouts, theme, notesMaster, layout media).
- Clears any section list that pointed at the removed slides.
- Flips the content type to presentationml.template.main+xml for the `.potx`.
- Resets docProps/app.xml (0 slides/notes) and sets a clean dc:title.

Usage:
  python build_potx.py --src deck.pptx --dst deck.potx --title "My Template"
  python build_potx.py --src deck.pptx --dst deck.potx --title "My Template" \
      --also-pptx deck-start.pptx
"""
from __future__ import annotations

import argparse
import io
import os
import re
import zipfile

from pptx import Presentation

APP_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes"><Template>{template}</Template><TotalTime>0</TotalTime><Words>0</Words><Application>Microsoft Office PowerPoint</Application><PresentationFormat>Widescreen</PresentationFormat><Paragraphs>0</Paragraphs><Slides>0</Slides><Notes>0</Notes><HiddenSlides>0</HiddenSlides><MMClips>0</MMClips><ScaleCrop>false</ScaleCrop><HeadingPairs><vt:vector size="4" baseType="variant"><vt:variant><vt:lpstr>Theme</vt:lpstr></vt:variant><vt:variant><vt:i4>1</vt:i4></vt:variant><vt:variant><vt:lpstr>Slide Titles</vt:lpstr></vt:variant><vt:variant><vt:i4>0</vt:i4></vt:variant></vt:vector></HeadingPairs><TitlesOfParts><vt:vector size="1" baseType="lpstr"><vt:lpstr>{theme}</vt:lpstr></vt:vector></TitlesOfParts><Company></Company><LinksUpToDate>false</LinksUpToDate><SharedDoc>false</SharedDoc><HyperlinksChanged>false</HyperlinksChanged><AppVersion>16.0000</AppVersion></Properties>"""

PRES_MAIN = b"application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"
TMPL_MAIN = b"application/vnd.openxmlformats-officedocument.presentationml.template.main+xml"


def drop_slides(prs: Presentation) -> int:
    """Remove every slide and its relationships, returning how many went."""
    n = len(prs.slides)
    while len(prs.slides):
        r_id = prs.slides._sldIdLst[0].rId
        prs.part.drop_rel(r_id)
        del prs.slides._sldIdLst[0]
    return n


def strip_sections(data: bytes) -> bytes:
    """Drop the section list, which would otherwise point at removed slides."""
    from lxml import etree

    root = etree.fromstring(data)
    targets = [
        node
        for node in root.iter()
        if isinstance(node.tag, str) and etree.QName(node).localname == "sectionLst"
    ]
    if not targets:
        return data
    for node in targets:
        parent = node.getparent()
        if parent is None:
            continue
        if etree.QName(parent).localname == "ext" and len(parent) == 1:
            holder = parent.getparent()
            if holder is not None:
                holder.remove(parent)
                if len(holder) == 0:
                    grand = holder.getparent()
                    if grand is not None:
                        grand.remove(holder)
        else:
            parent.remove(node)
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def build_parts(src: str):
    """Return (zip items, theme name, removed slide count) for a slide-free deck."""
    from lxml import etree

    prs = Presentation(src)
    removed = drop_slides(prs)
    buf = io.BytesIO()
    prs.save(buf)
    buf.seek(0)

    items = []
    theme = "Office Theme"
    with zipfile.ZipFile(buf) as zin:
        for info in zin.infolist():
            data = zin.read(info.filename)
            if info.filename == "ppt/presentation.xml":
                data = strip_sections(data)
            items.append((info, data))

    for info, data in items:
        if info.filename == "ppt/theme/theme1.xml":
            try:
                theme = etree.fromstring(data).get("name") or theme
            except Exception:
                pass
            break
    return items, theme, removed


def write_package(items, theme: str, out_path: str, is_template: bool, title: str,
                  template_name: str) -> None:
    """Write a package, flipping the content type and resetting the metadata."""
    main = TMPL_MAIN if is_template else PRES_MAIN
    app = APP_XML.format(template=template_name, theme=theme).encode("utf-8")

    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for info, data in items:
            if info.filename == "[Content_Types].xml":
                data = data.replace(PRES_MAIN, main).replace(TMPL_MAIN, main)
            elif info.filename == "docProps/app.xml":
                data = app
            elif info.filename == "docProps/core.xml":
                text = data.decode("utf-8", errors="replace")
                text = re.sub(r"<dc:title>.*?</dc:title>", f"<dc:title>{title}</dc:title>", text, count=1)
                data = text.encode("utf-8")
            zout.writestr(info, data)

    os.makedirs(os.path.dirname(os.path.abspath(out_path)) or ".", exist_ok=True)
    with open(out_path, "wb") as fh:
        fh.write(out.getvalue())

    size_mb = os.path.getsize(out_path) / (1024 * 1024)
    print(f"wrote {out_path}  ({size_mb:.2f} MB)")


def main() -> None:
    ap = argparse.ArgumentParser(description="Build a clean .potx (and optionally an empty .pptx) from a demo .pptx")
    ap.add_argument("--src", required=True, help="source .pptx demo deck")
    ap.add_argument("--dst", required=True, help="destination .potx")
    ap.add_argument("--title", required=True, help="dc:title for the package(s)")
    ap.add_argument("--also-pptx", metavar="PATH",
                    help="also write an editable slide-free .pptx at this path")
    args = ap.parse_args()

    src = os.path.abspath(args.src)
    dst = os.path.abspath(args.dst)
    for out in (dst, os.path.abspath(args.also_pptx) if args.also_pptx else None):
        if out and out == src:
            ap.error(f"refusing to overwrite the source deck: {out}")

    items, theme, removed = build_parts(src)
    potx_name = os.path.basename(dst)
    write_package(items, theme, dst, is_template=True, title=args.title, template_name=potx_name)
    print(f"  removed slides: {removed}")
    print(f"  theme: {theme}")

    if args.also_pptx:
        write_package(items, theme, os.path.abspath(args.also_pptx), is_template=False,
                      title=args.title, template_name=potx_name)


if __name__ == "__main__":
    main()
