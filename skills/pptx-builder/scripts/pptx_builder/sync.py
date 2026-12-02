"""Synchronise a Markdown deck into an existing generated PPTX.

``--patch`` changes only slides whose Markdown content actually changed.
Slides whose content is unchanged keep their slide part, so manual edits made
in PowerPoint survive.  No PDF/PNG rendering is involved.

A sidecar manifest (``<output>.sync.json``) records the identity and fingerprint
of every slide.  The fingerprint is derived from the slide's layout and YAML
data, not from the rendered shape XML.
"""
from __future__ import annotations

import hashlib
import json
import os
import tempfile
from copy import deepcopy
from pathlib import Path
from typing import Any

from pptx import Presentation
from pptx.enum.shapes import PP_PLACEHOLDER
from pptx.enum.text import PP_ALIGN
from pptx.opc.constants import RELATIONSHIP_TYPE as RT

from .builder import BuildError, _footer_text, _guard, _sections, build
from .parser import DeckSpec, SlideSpec
from .primitives import fmt_run
from .template import set_sections
from .theme import FOOTNOTE_SIZE

MANIFEST_VERSION = 1


class SyncError(ValueError):
    pass


# ------------------------------------------------------------------ fingerprint
def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, default=str,
                      separators=(",", ":"))


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def slide_fingerprint(slide: SlideSpec) -> str:
    """Identity of the *content* of a slide, independent of its position.

    Legacy manifests keep the original two-key formula so existing decks can
    still be patched after the declarative v2 upgrade.  Declarative slides are
    identified by their base plus element data.
    """
    if slide.mode == "declarative":
        payload = {"mode": slide.mode, "base": slide.base, "data": slide.data}
    else:
        payload = {"layout": slide.layout, "data": slide.data}
    return _sha256(_canonical(payload))


def deck_fingerprint(spec: DeckSpec) -> str:
    return _sha256(_canonical({
        "title": spec.title,
        "subtitle": spec.subtitle,
        "date": spec.date,
        "footer": spec.footer,
    }))


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def manifest_path(output_path: Path) -> Path:
    return output_path.with_suffix(".sync.json")


# --------------------------------------------------------------------- manifest
def write_manifest(output_path: Path, spec: DeckSpec, template_path: Path) -> Path:
    """Write the sidecar manifest for a freshly built or patched deck."""
    prs = Presentation(str(output_path))
    rid_by_part, elem_by_rid = _slide_index(prs)
    part_by_rid = {rid: part for part, rid in rid_by_part.items()}

    slides = []
    for position, sld_id in enumerate(prs.slides._sldIdLst, 1):
        rid = sld_id.rId
        part = part_by_rid.get(rid, "")
        source = next((s for s in spec.slides if s.number == position), None)
        slides.append({
            "position": position,
            "partname": part,
            "sldId": sld_id.get("id"),
            "fingerprint": slide_fingerprint(source) if source else "",
            "mode": source.mode if source else "",
            "layout": source.layout if source else "",
            "base": source.base if source else "",
            "section": source.section if source else "",
        })

    manifest = {
        "version": MANIFEST_VERSION,
        "tool": "pptx-builder",
        "source": str(spec.path.resolve()),
        "source_name": spec.path.name,
        "template": {
            "path": str(template_path.resolve()),
            "name": template_path.name,
            "sha256": file_sha256(template_path),
        },
        "deck": {
            "fingerprint": deck_fingerprint(spec),
            "title": spec.title,
            "subtitle": spec.subtitle,
            "date": spec.date,
            "footer": spec.footer,
        },
        "slides": slides,
    }
    target = manifest_path(output_path)
    target.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
                      encoding="utf-8")
    return target


def load_manifest(output_path: Path) -> dict[str, Any]:
    path = manifest_path(output_path)
    if not path.exists():
        raise SyncError(
            f"no sync manifest at {path.name}; run --build once before --patch"
        )
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SyncError(f"cannot read sync manifest: {exc}") from exc
    if not isinstance(data, dict) or data.get("version") != MANIFEST_VERSION:
        raise SyncError("unsupported sync manifest version; run --build")
    return data


# ---------------------------------------------------------------- pptx plumbing
def _slide_index(prs: Presentation) -> tuple[dict[str, str], dict[str, Any]]:
    """Return partname -> rId and rId -> sldId element maps."""
    rid_by_part: dict[str, str] = {}
    elem_by_rid: dict[str, Any] = {}
    for rid, rel in prs.part.rels.items():
        if rel.reltype == RT.SLIDE:
            rid_by_part[str(rel.target_part.partname)] = rid
    for element in prs.slides._sldIdLst:
        elem_by_rid[element.rId] = element
    return rid_by_part, elem_by_rid


def _find_layout(prs: Presentation, name: str):
    for master in prs.slide_masters:
        for layout in master.slide_layouts:
            if layout.name == name:
                return layout
    return prs.slide_masters[2].slide_layouts[10]


def _layout_in(prs: Presentation, fresh_layout):
    """Map a layout from a freshly built deck onto this presentation.

    Layout names repeat across the template masters, so we match on the part
    name instead.  Without this, a recreated cover or dark slide could be
    attached to the wrong master and lose its chrome.
    """
    try:
        target = str(fresh_layout.part.partname)
    except Exception:
        target = ""
    if target:
        for master in prs.slide_masters:
            for layout in master.slide_layouts:
                if str(layout.part.partname) == target:
                    return layout
    return _find_layout(prs, fresh_layout.name)


def _copy_shapes(src_slide, dst_slide) -> None:
    """Replace the destination slide's shapes with copies of the source shapes.

    All layouts draw with native shapes and the theme font; no per-slide image
    or hyperlink relationships are created, so copying the XML is sufficient.
    """
    src = src_slide.shapes._spTree
    dst = dst_slide.shapes._spTree
    for element in list(dst)[2:]:
        dst.remove(element)
    for element in list(src)[2:]:
        dst.append(deepcopy(element))


def _copy_notes(src_slide, dst_slide) -> None:
    src_text = src_slide.notes_slide.notes_text_frame.text
    dst_slide.notes_slide.notes_text_frame.text = src_text


def _patch_footers(prs: Presentation, footer: str, date: str) -> None:
    """Refresh slide numbers and footer text without redrawing any slide."""
    cover_layout = prs.slide_masters[0].slide_layouts[0]
    for number, slide in enumerate(prs.slides, 1):
        for ph in slide.placeholders:
            ptype = ph.placeholder_format.type
            if ptype == PP_PLACEHOLDER.FOOTER:
                ph.text = footer
                for p in ph.text_frame.paragraphs:
                    p.alignment = PP_ALIGN.CENTER
                    for run in p.runs:
                        fmt_run(run, FOOTNOTE_SIZE, False)
            elif ptype == PP_PLACEHOLDER.SLIDE_NUMBER:
                ph.text = str(number)
                for p in ph.text_frame.paragraphs:
                    p.alignment = PP_ALIGN.RIGHT
                    for run in p.runs:
                        fmt_run(run, FOOTNOTE_SIZE, False)
        if slide.slide_layout is cover_layout:
            for ph in slide.placeholders:
                if ph.placeholder_format.idx == 13:
                    ph.text = date or footer
                    for p in ph.text_frame.paragraphs:
                        for run in p.runs:
                            fmt_run(run, 10, False)


# ------------------------------------------------------------------- main patch
def patch(spec: DeckSpec, template_path: Path, output_path: Path) -> dict[str, object]:
    """Synchronise ``spec`` into ``output_path`` in place."""
    _guard(output_path, template_path)
    if not output_path.exists():
        raise SyncError(f"deck not found: {output_path}; run --build first")
    if not template_path.exists():
        raise BuildError(f"template not found: {template_path}")

    manifest = load_manifest(output_path)
    recorded = (manifest.get("template") or {}).get("sha256", "")
    if recorded and recorded != file_sha256(template_path):
        raise SyncError("template changed since the last build; run --build")

    prs = Presentation(str(output_path))
    rid_by_part, elem_by_rid = _slide_index(prs)
    slide_by_part = {part: prs.part.related_slide(rid)
                     for part, rid in rid_by_part.items()}
    fresh_slides: list[Any] = []
    old_slides = manifest.get("slides") or []

    with tempfile.TemporaryDirectory(prefix="pptx-sync-") as tmp:
        fresh_path = Path(tmp) / "fresh.pptx"
        build(spec, template_path, fresh_path)
        fresh_prs = Presentation(str(fresh_path))
        fresh_slides = list(fresh_prs.slides)

        # Match new slides to old ones by fingerprint, preferring the nearest
        # position when the same fingerprint occurs more than once.
        used: set[int] = set()
        plan: list[tuple[SlideSpec, str, dict[str, Any] | None]] = []
        for index, slide in enumerate(spec.slides):
            fp = slide_fingerprint(slide)
            candidates = [
                j for j, old in enumerate(old_slides)
                if j not in used and old.get("fingerprint") == fp
            ]
            if candidates:
                j = min(candidates, key=lambda j: abs(j - index))
                used.add(j)
                plan.append((slide, fp, old_slides[j]))
            else:
                plan.append((slide, fp, None))

        new_order: list[Any] = []
        created = 0
        reused = 0
        for slide, fp, old in plan:
            part = old.get("partname", "") if old else ""
            if part and part in slide_by_part and part in rid_by_part:
                rid = rid_by_part[part]
                new_order.append(elem_by_rid[rid])
                reused += 1
                continue
            fresh_slide = fresh_slides[slide.number - 1]
            new_slide = prs.slides.add_slide(
                _layout_in(prs, fresh_slide.slide_layout)
            )
            _copy_shapes(fresh_slide, new_slide)
            _copy_notes(fresh_slide, new_slide)
            new_order.append(prs.slides._sldIdLst[-1])
            created += 1

        deleted = 0
        for j, old in enumerate(old_slides):
            if j in used:
                continue
            part = old.get("partname", "")
            rid = rid_by_part.get(part)
            if not rid:
                continue
            element = elem_by_rid.get(rid)
            if element is not None and element.getparent() is not None:
                element.getparent().remove(element)
                prs.part.drop_rel(rid)
                deleted += 1

        sld_id_lst = prs.slides._sldIdLst
        for element in list(sld_id_lst):
            sld_id_lst.remove(element)
        for element in new_order:
            sld_id_lst.append(element)

        deck_changed = deck_fingerprint(spec) != (manifest.get("deck") or {}).get("fingerprint")
        footer = _footer_text(spec)
        if deck_changed:
            prs.core_properties.title = spec.title or spec.path.stem
            prs.core_properties.subject = spec.subtitle
            prs.core_properties.author = str(spec.deck.get("author", "")).strip() or "pptx-builder"
            prs.core_properties.comments = "Built from Markdown with pptx-builder."
        _patch_footers(prs, footer, spec.date)
        set_sections(prs, _sections(spec))

        output_path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(prefix="pptx-patch-", suffix=".pptx",
                                        dir=str(output_path.parent))
        os.close(fd)
        tmp = Path(tmp_name)
        try:
            prs.save(tmp)
            os.replace(tmp, output_path)
        finally:
            if tmp.exists():
                try:
                    tmp.unlink()
                except OSError:
                    pass

    mf = write_manifest(output_path, spec, template_path)
    return {
        "slides": len(spec.slides),
        "reused": reused,
        "created": created,
        "deleted": deleted,
        "metadata_changed": deck_changed,
        "output": output_path,
        "manifest": mf,
    }
