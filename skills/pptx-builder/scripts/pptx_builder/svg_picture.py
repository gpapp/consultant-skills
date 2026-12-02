"""Embed an SVG icon in a slide as a real ``svgBlip`` picture.

python-pptx cannot open SVG with ``add_picture()`` — Pillow, which it uses to
read image headers, has no SVG reader.  PowerPoint has supported SVG since
2016 through a two-part arrangement: the picture carries a normal raster
``a:blip`` for old clients and, inside ``a:extLst``, an ``asvg:svgBlip`` that
points at the vector part.  Both parts are created here by hand.

The raster half is a faithful render of the same markup, so a client that
ignores the vector half still shows the right icon rather than a blank.
"""
from __future__ import annotations

import io
from pathlib import Path

from lxml import etree
from pptx.opc.package import Part
from pptx.opc.packuri import PackURI
from pptx.oxml.ns import qn
from pptx.util import Inches

from .icons import SVG_CONTENT_TYPE

ASVG_NS = "http://schemas.microsoft.com/office/drawing/2016/SVG/main"
SVG_EXT_URI = "{96DAC541-7B7A-43D3-8B79-37D633B846F1}"
IMAGE_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image"


class SvgUnavailable(RuntimeError):
    """Raised when the SVG cannot be rendered to its raster fallback."""


def _rasterise(svg_bytes: bytes, width_px: int) -> bytes:
    """Render the SVG to PNG for the fallback half of the picture."""
    try:
        import cairosvg
    except ImportError as exc:  # pragma: no cover - environment problem
        raise SvgUnavailable(
            "cairosvg is needed to rasterise the SVG fallback; "
            "install it with 'pip install cairosvg', or set graphic: glyph"
        ) from exc
    try:
        return cairosvg.svg2png(bytestring=svg_bytes, output_width=int(width_px))
    except Exception as exc:  # cairosvg raises bare OSError for missing cairo DLLs
        raise SvgUnavailable(f"could not render the SVG icon: {exc}") from exc


def _next_media_name(slide, suffix: str = ".svg") -> PackURI:
    """Pick an unused /ppt/media part name so icon parts never collide."""
    taken: set[str] = set()
    for part in slide.part.package.iter_parts():
        taken.add(str(part.partname))
    index = 1
    while f"/ppt/media/icon{index}{suffix}" in taken:
        index += 1
    return PackURI(f"/ppt/media/icon{index}{suffix}")


def _attach_vector(picture, svg_bytes: bytes) -> str:
    """Add the SVG part, relate it to the slide and hang it off the blip."""
    slide_part = picture.part
    svg_part = Part(_next_media_name(picture), SVG_CONTENT_TYPE,
                    slide_part.package, svg_bytes)
    rel_id = slide_part.relate_to(svg_part, IMAGE_REL)

    blip = picture._element.find(".//" + qn("a:blip"))
    if blip is None:  # pragma: no cover - add_picture always writes a blip
        raise SvgUnavailable("the inserted picture has no blip to extend")

    ext_lst = blip.find(qn("a:extLst"))
    if ext_lst is None:
        ext_lst = etree.SubElement(blip, qn("a:extLst"))
    ext = etree.SubElement(ext_lst, qn("a:ext"))
    ext.set("uri", SVG_EXT_URI)
    svg_blip = etree.SubElement(ext, f"{{{ASVG_NS}}}svgBlip", nsmap={"asvg": ASVG_NS})
    svg_blip.set(qn("r:embed"), rel_id)
    return rel_id


def add_svg_picture(slide, svg_bytes: bytes, x: float, y: float,
                    w: float, h: float, dpi: int = 300):
    """Place an SVG icon on the slide, sized in inches.

    ``dpi`` only affects the fallback bitmap, never the vector: 300 keeps the
    raster half crisp on a projector or a printed handout.
    """
    width_px = max(64, min(1500, int(w * dpi)))
    png = _rasterise(svg_bytes, width_px)
    picture = slide.shapes.add_picture(
        io.BytesIO(png), Inches(x), Inches(y), Inches(w), Inches(h)
    )
    _attach_vector(picture, svg_bytes)
    return picture


def svg_bytes_from_file(path: str | Path) -> bytes:
    return Path(path).read_bytes()
