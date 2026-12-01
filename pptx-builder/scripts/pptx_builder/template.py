"""Load a .potx/.pptx template as a clean presentation.

python-pptx refuses a .potx package because its main part content type is
template.main+xml.  The loader makes a temporary .pptx copy with that one
content type changed, then removes the template's sample slides and sections.
The masters, layouts, theme, images and notes masters are preserved.
"""
from __future__ import annotations

import os
import tempfile
import zipfile
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.oxml.ns import qn

P14_NS = "http://schemas.microsoft.com/office/powerpoint/2010/main"
SECTION_EXT_URI = "{521415D9-36F7-43E2-AB2F-B90AF26B5E84}"


def _make_pptx_copy(potx: Path) -> Path:
    """Copy a .potx package to a temporary .pptx with the main type patched."""
    fd, name = tempfile.mkstemp(prefix="pptx-template-", suffix=".pptx")
    os.close(fd)
    out = Path(name)
    with zipfile.ZipFile(potx) as zin, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "[Content_Types].xml":
                text = data.decode("utf-8")
                text = text.replace(
                    "application/vnd.openxmlformats-officedocument.presentationml.template.main+xml",
                    "application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml",
                )
                data = text.encode("utf-8")
            zout.writestr(item, data)
    return out


def delete_all_slides(prs: Presentation) -> None:
    sld_id_lst = prs.slides._sldIdLst
    for sld_id in list(sld_id_lst):
        r_id = sld_id.rId
        if r_id:
            prs.part.drop_rel(r_id)
        sld_id_lst.remove(sld_id)


def clear_sections(prs: Presentation) -> None:
    """Remove any p14:sectionLst extension inherited from the template."""
    pres = prs.part._element
    ext_lst = pres.find(qn("p:extLst"))
    if ext_lst is None:
        return
    for ext in list(ext_lst):
        if any(child.tag == f"{{{P14_NS}}}sectionLst" for child in ext):
            ext_lst.remove(ext)
    if len(ext_lst) == 0:
        pres.remove(ext_lst)


def set_sections(prs: Presentation, sections: list[tuple[str, int, int]]) -> None:
    """Replace sections with (name, start_slide, end_slide) 1-based ranges."""
    clear_sections(prs)
    if not sections:
        return

    pres = prs.part._element
    ext_lst = pres.find(qn("p:extLst"))
    if ext_lst is None:
        ext_lst = etree.SubElement(pres, qn("p:extLst"))
    ext = etree.SubElement(ext_lst, qn("p:ext"))
    ext.set("uri", SECTION_EXT_URI)
    section_lst = etree.SubElement(ext, f"{{{P14_NS}}}sectionLst")
    ids = [s.get("id") for s in prs.slides._sldIdLst]

    for name, start, end in sections:
        sec = etree.SubElement(section_lst, f"{{{P14_NS}}}section")
        sec.set("name", name)
        import uuid

        sec.set("id", "{" + str(uuid.uuid4()).upper() + "}")
        lst = etree.SubElement(sec, f"{{{P14_NS}}}sldIdLst")
        for idx in range(start - 1, end):
            sld = etree.SubElement(lst, f"{{{P14_NS}}}sldId")
            sld.set("id", ids[idx])


class Template:
    """A clean presentation with layout lookup helpers."""

    def __init__(self, potx: Path):
        self.source = potx.resolve()
        self._temp = _make_pptx_copy(self.source) if self.source.suffix.lower() == ".potx" else None
        self.prs = Presentation(str(self._temp or self.source))
        delete_all_slides(self.prs)
        clear_sections(self.prs)
        self._validate()

    def _validate(self) -> None:
        if len(self.prs.slide_masters) != 4:
            raise ValueError(f"expected 4 slide masters, found {len(self.prs.slide_masters)}")
        if abs(self.prs.slide_width - 12192000) > 1000 or abs(self.prs.slide_height - 6858000) > 1000:
            raise ValueError("template is not 13.33 x 7.50 in (16:9)")
        # The sample slides must be gone.
        if len(self.prs.slides) != 0:
            raise ValueError("template still contains sample slides")

    def layout(self, layout_name: str):
        for master in self.prs.slide_masters:
            for layout in master.slide_layouts:
                if layout.name == layout_name:
                    return layout
        raise KeyError(f"layout not found: {layout_name}")

    def cover_layout(self):
        return self.prs.slide_masters[0].slide_layouts[0]

    def chapter_layout(self):
        return self.prs.slide_masters[1].slide_layouts[0]

    def content_layout(self):
        return self.layout("2.3.1 slide title only")

    def close(self) -> None:
        if self._temp and self._temp.exists():
            try:
                self._temp.unlink()
            except OSError:
                pass
