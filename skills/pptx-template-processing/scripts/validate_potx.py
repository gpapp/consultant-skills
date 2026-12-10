"""Validate a .potx template package.

Checks: broken rel targets, undeclared parts, override/part mismatches,
content type, slide/layout/master counts, app.xml metadata, and that the
package is python-pptx-openable after flipping content type back to .pptx.

Usage:
  python validate_potx.py path/to/file.potx
"""
from __future__ import annotations

import os
import posixpath
import sys
import tempfile
import zipfile

from lxml import etree

CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"
EP_NS = "http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"
P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"

TMPL_MAIN = b"application/vnd.openxmlformats-officedocument.presentationml.template.main+xml"
PRES_MAIN = b"application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"


def validate(path: str) -> int:
    problems: list[str] = []
    with zipfile.ZipFile(path) as z:
        names = set(z.namelist())

        # relationship targets
        for rel_name in [n for n in names if n.endswith(".rels")]:
            base = posixpath.dirname(posixpath.dirname(rel_name))
            root = etree.fromstring(z.read(rel_name))
            for rel in root:
                if rel.get("TargetMode") == "External":
                    continue
                target = posixpath.normpath(posixpath.join(base, rel.get("Target")))
                if target not in names:
                    problems.append(f"broken rel: {rel_name} -> {target}")

        # content types coverage
        ct = etree.fromstring(z.read("[Content_Types].xml"))
        defaults = {d.get("Extension").lower() for d in ct.findall(f"{{{CT_NS}}}Default")}
        overrides = {o.get("PartName").lstrip("/") for o in ct.findall(f"{{{CT_NS}}}Override")}
        for name in names:
            if name == "[Content_Types].xml" or name.endswith("/"):
                continue
            ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""
            if name not in overrides and ext not in defaults:
                problems.append(f"undeclared part: {name}")
        for ov in overrides:
            if ov not in names:
                problems.append(f"override without part: {ov}")

        app = etree.fromstring(z.read("docProps/app.xml"))
        meta = {
            tag: (app.findtext(f"{{{EP_NS}}}{tag}") or "")
            for tag in ("Template", "Slides", "Notes", "HiddenSlides", "Words", "Paragraphs")
        }
        titles_el = app.find(f"{{{EP_NS}}}TitlesOfParts")
        titles: list[str] = []
        if titles_el is not None:
            vec = titles_el.find("{http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes}vector")
            if vec is not None:
                titles = [(v.text or "") for v in vec]

        pres = etree.fromstring(z.read("ppt/presentation.xml"))
        slide_ids = pres.findall(f".//{{{P_NS}}}sldId")
        content_types_bytes = z.read("[Content_Types].xml")
        is_template = TMPL_MAIN in content_types_bytes

        slide_parts = [n for n in names if n.startswith("ppt/slides/slide") and n.endswith(".xml")]
        layouts = [n for n in names if n.startswith("ppt/slideLayouts/slideLayout") and n.endswith(".xml")]
        masters = [n for n in names if n.startswith("ppt/slideMasters/slideMaster") and n.endswith(".xml")]
        media = [n for n in names if n.startswith("ppt/media/") and not n.endswith("/")]

        # semantic checks
        if not is_template:
            problems.append("content type is not presentationml.template.main+xml")
        if slide_parts or slide_ids:
            problems.append(f"slides remain: parts={len(slide_parts)} sldIds={len(slide_ids)}")
        if meta.get("Slides") != "0":
            problems.append(f"app.xml Slides={meta.get('Slides')} (expected 0)")
        if meta.get("Notes") != "0":
            problems.append(f"app.xml Notes={meta.get('Notes')} (expected 0)")

        print(f"== {os.path.basename(path)}")
        print(f"  template content type: {is_template}")
        print(f"  slide parts: {len(slide_parts)}  sldIds: {len(slide_ids)}")
        print(f"  layouts: {len(layouts)}  masters: {len(masters)}")
        print(f"  media: {len(media)}")
        print(f"  app.xml: {meta}")
        print(f"  titles of parts: {titles}")
        print(f"  problems: {len(problems)}")
        for p in problems:
            print(f"   - {p}")

    # python-pptx open probe (flip to presentation content type)
    probe = os.path.join(tempfile.gettempdir(), "potx_probe.pptx")
    try:
        with zipfile.ZipFile(path) as z, zipfile.ZipFile(probe, "w", zipfile.ZIP_DEFLATED) as out:
            for item in z.infolist():
                data = z.read(item.filename)
                if item.filename == "[Content_Types].xml":
                    data = data.replace(TMPL_MAIN, PRES_MAIN)
                out.writestr(item, data)
        from pptx import Presentation

        prs = Presentation(probe)
        layouts_count = sum(len(m.slide_layouts) for m in prs.slide_masters)
        print(f"  python-pptx open: ok (slides={len(prs.slides)}, layouts={layouts_count})")
    except Exception as e:  # noqa: BLE001
        problems.append(f"python-pptx open failed: {e}")
        print(f"  python-pptx open: FAILED ({e})")
    finally:
        if os.path.exists(probe):
            os.remove(probe)

    return 1 if problems else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: python validate_potx.py <file.potx>")
        raise SystemExit(2)
    raise SystemExit(validate(sys.argv[1]))
