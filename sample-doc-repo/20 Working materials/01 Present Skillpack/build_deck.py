#!/usr/bin/env python3
"""Generate Using-the-Consulting-Pack.pptx from Using-the-Consulting-Pack.md."""
import re
from pathlib import Path
from pptx import Presentation
from pptx.util import Pt, Inches
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, PP_PLACEHOLDER
from pptx.enum.text import MSO_AUTO_SIZE, MSO_ANCHOR
from pptx.oxml.xmlchemy import OxmlElement

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / ".." / ".." / "10 Templates" / "00 Document Skillpack" / "Document-Skillpack-editable.pptx"
MD = HERE / "Using-the-Consulting-Pack.md"
OUT = HERE / "Using-the-Consulting-Pack.pptx"
ICON_DIR = (HERE / ".." / ".." / "10 Templates" / "00 Document Skillpack" / "assets" / "icon-pack" / "feather").resolve()

ICON_MAP = {
    "Material is scattered": "search",
    "AI context resets every session": "refresh-cw",
    "Deliverables drift": "alert-triangle",
    "Document management first": "file-text",
    "Skills that work the material": "tool",
    "Agents and portability": "cpu",
    "setup-document-repo": "folder-plus",
    "pptx-template-processing": "layout",
    "processing-raw-intake": "file-text",
    "pptx-builder": "layout",
    "conceptual-agreement": "users",
    "winning-proposal-architecture": "file-text",
    "retainer-architecture": "repeat",
    "multi-threading-enterprise-deals": "users",
    "twelve-vector-account-expansion": "trending-up",
    "linkedin-authority-system": "linkedin",
    "industry-objection-playbook": "shield",
    "ai-mode": "search",
    "Engagement vault": "database",
    "Client template pack": "package",
    "Proposal and pitch": "send",
    "Account growth": "trending-up",
    "Verified research": "check-circle",
    "Industry objection": "shield",
    "Install": "download",
    "Update": "refresh-cw",
    "Where is it installed?": "folder",
    "1 · Intake": "download",
    "2 · Template": "layout",
    "3 · Research": "search",
    "4 · Build": "code",
    "5 · Shape the deal": "users",
    "What it creates": "folder-plus",
    "What it is for": "target",
}


def simple_field(body, key):
    m = re.search(r"^\*\*" + re.escape(key) + r":\*\*\s*(.+)$", body, re.M)
    return m.group(1).strip() if m else None


def multi_field(body, key):
    m = re.search(r"\*\*" + re.escape(key) + r":\*\*\s*(.*?)(?=\n\*\*|\Z)", body, re.S)
    return m.group(1).strip() if m else None


def clean(text):
    if text is None:
        return None
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = text.replace("`", "")
    return text.strip()


def field(body, key):
    if key in ("Left card", "Right card"):
        return multi_field(body, key)
    return simple_field(body, key)


def parse_table(body):
    rows = []
    for line in body.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not cells or cells[0].lower() in ("card", "#", "---", "entry") or set(cells[0]) <= set("-:"):
            continue
        if all(set(c) <= set("-:") for c in cells):
            continue
        rows.append(cells)
    return rows


def parse_slides(text):
    slides = []
    for block in re.split(r"\n(?=## )", text):
        if not block.strip().startswith("## Slide"):
            continue
        lines = block.strip().splitlines()
        heading = lines[0]
        body = "\n".join(lines[1:])
        title = clean(field(body, "Title"))
        subtitle = clean(field(body, "Sub-title"))
        date = clean(field(body, "Date"))
        kicker = clean(field(body, "Kicker"))
        left = clean(field(body, "Left card"))
        right = clean(field(body, "Right card"))
        contact = clean(field(body, "Contact block"))
        closing = clean(field(body, "Closing line"))
        tables = parse_table(body)
        bullets = [clean(ln[2:].strip()) for ln in body.splitlines() if ln.strip().startswith("- ")]
        contents = []
        cards = []
        if tables:
            first = tables[0]
            if len(first) >= 2 and (first[0] == "#" or (first[0].isdigit() if first[0] else False)):
                contents = [[clean(c) for c in row] for row in tables]
            else:
                cards = [[clean(c) for c in row] for row in tables]
        lr_cards = []
        if left:
            v = left.splitlines()
            if v and v[0].strip() == "What it creates":
                left = "\n".join(v[1:]).strip()
            lr_cards.append(("What it creates", left))
        if right:
            v = right.splitlines()
            if v and v[0].strip() == "What it is for":
                right = "\n".join(v[1:]).strip()
            lr_cards.append(("What it is for", right))
        slides.append({
            "heading": heading, "title": title or heading, "subtitle": subtitle, "date": date,
            "kicker": kicker, "cards": cards, "lr_cards": lr_cards, "contents": contents,
            "contact": contact, "closing": closing, "bullets": bullets,
        })
    return slides


def add_title_slide(prs, title, subtitle=None, date=None):
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.shapes.title.text = title
    ensure_footer(slide)
    for ph in slide.placeholders:
        t = ph.placeholder_format.type
        if t == 4 and subtitle:  # subtitle
            ph.text = subtitle
        elif t == 16 and date:  # date
            ph.text = date
    return slide


def add_bullets_slide(prs, title, bullets):
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = title
    for ph in slide.placeholders:
        if ph.placeholder_format.type != 1:
            tf = ph.text_frame
            tf.word_wrap = True
            if bullets:
                tf.text = ""
                from pptx.oxml.ns import qn
                for i, b in enumerate(bullets):
                    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                    p.text = b
                    pPr = p._p.get_or_add_pPr()
                    pPr.set("marL", str(int(Inches(0.3))))
                    pPr.set("indent", str(int(Inches(-0.3))))
                    buChar = OxmlElement("a:buChar")
                    buChar.set("char", "\u2022")
                    pPr.append(buChar)
                    spcAft = OxmlElement("a:spcAft")
                    spcPts = OxmlElement("a:spcPts")
                    spcPts.set("val", "600")
                    spcAft.append(spcPts)
                    pPr.append(spcAft)
            break
    return slide


def est_lines(text, width_in, font_pt):
    cpl = max(8, int(width_in * (1000.0 / font_pt)))
    lines = 0
    for para in text.splitlines():
        para = para.strip()
        if not para:
            lines += 1
            continue
        words = para.split()
        cur = ""
        for w in words:
            if len(cur) + len(w) + 1 <= cpl:
                cur = (cur + " " + w).strip()
            else:
                if cur:
                    lines += 1
                cur = w
        if cur:
            lines += 1
    return max(1, lines)


def est_card_height(name, body, width_in):
    title_lines = est_lines(name, width_in - 0.75, 13)
    body_lines = est_lines(body, width_in - 0.35, 11)
    total = title_lines + body_lines
    height = 0.6 + total * 0.34 + 0.5
    return max(2.4, height)


def set_shape_gradient(shape):
    fill = shape.fill
    fill.gradient()
    # build 3 stops
    gsLst = None
    for el in fill._fill._element.iter():
        if el.tag.endswith("}gsLst"):
            gsLst = el
            break
    # ensure 3 stops
    while len(gsLst) < 3:
        gs = OxmlElement("a:gs")
        gs.set("pos", "50000")
        sf = OxmlElement("a:srgbClr")
        sf.set("val", "1E2A6E")
        gs.append(sf)
        gsLst.append(gs)
    stops = fill.gradient_stops
    stops[0].position = 0.0
    stops[0].color.rgb = RGBColor(0x0A, 0x3A, 0x52)
    stops[1].position = 0.5
    stops[1].color.rgb = RGBColor(0x1E, 0x2A, 0x6E)
    stops[2].position = 1.0
    stops[2].color.rgb = RGBColor(0x3B, 0x1D, 0x66)


def icon_path(name):
    if name not in ICON_MAP:
        return None
    p = ICON_DIR / (ICON_MAP[name] + ".png")
    return p if p.exists() else None


def draw_card(slide, x, y, w, h, title, body):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    try:
        shape.adjustments[0] = 0.05
    except Exception:
        pass
    set_shape_gradient(shape)
    shape.line.color.rgb = RGBColor(0x56, 0x5B, 0x7D)
    shape.line.width = Pt(1)

    tf = shape.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = Inches(0.2)
    tf.margin_right = Inches(0.2)
    tf.margin_top = Inches(0.2)
    tf.margin_bottom = Inches(0.2)

    p = tf.paragraphs[0]
    p.text = ""
    run = p.add_run()
    run.text = title
    run.font.bold = True
    run.font.size = Pt(13)
    run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    from pptx.oxml.ns import qn
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(int(Inches(0.45))))
    pPr.set("algn", "l")
    p.space_after = Pt(28)

    for line in body.splitlines():
        line = line.strip()
        if not line:
            continue
        bullet = ""
        if line.startswith("- "):
            line = line[2:].strip()
            bullet = "• "
        para = tf.add_paragraph()
        para.alignment = None
        run = para.add_run()
        run.text = bullet + line
        run.font.size = Pt(11)
        run.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
        para.space_after = Pt(3)
        pPr = para._p.get_or_add_pPr()
        pPr.set("algn", "l")

    # icon circle
    d = 0.42
    circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + 0.15), Inches(y + 0.15), Inches(d), Inches(d))
    circle.fill.solid()
    circle.fill.fore_color.rgb = RGBColor(0x00, 0x00, 0x00)
    circle.line.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    circle.line.width = Pt(1.5)

    ip = icon_path(title)
    if ip is not None:
        icon_size = 0.26
        off = (d - icon_size) / 2
        slide.shapes.add_picture(str(ip), Inches(x + 0.15 + off), Inches(y + 0.15 + off),
                                width=Inches(icon_size), height=Inches(icon_size))


def add_card_slide(prs, title, cards):
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    slide.shapes.title.text = title

    n = len(cards)
    if n <= 1:
        cols = 1
    elif n == 2:
        cols = 2
    elif n == 3:
        cols = 3
    elif n <= 4:
        cols = 2
    elif n <= 6:
        cols = 3
    else:
        cols = 4

    gap = 0.2
    left = 0.5
    top = 1.3
    content_width = 12.333
    card_w = (content_width - (cols - 1) * gap) / cols

    rows = [cards[i:i + cols] for i in range(0, n, cols)]
    y = top
    available = 6.8 - top
    row_count = len(rows)
    target_row_h = (available - (row_count - 1) * gap) / row_count if row_count else available
    target_row_h = min(target_row_h, 3.0)
    for row in rows:
        heights = [est_card_height(c[0], c[1] if len(c) > 1 else "", card_w) for c in row]
        content_h = max(heights) if heights else 1.0
        row_h = max(content_h, target_row_h)
        for j, card in enumerate(row):
            name = card[0] if len(card) > 0 else ""
            body = card[1] if len(card) > 1 else ""
            x = left + j * (card_w + gap)
            draw_card(slide, x, y, card_w, row_h, name, body)
        y += row_h + gap
    return slide


def ensure_footer(slide):
    layout = slide.slide_layout
    for ph in layout.placeholders:
        if ph.placeholder_format.type in (PP_PLACEHOLDER.DATE, PP_PLACEHOLDER.FOOTER, PP_PLACEHOLDER.SLIDE_NUMBER):
            slide.shapes.clone_placeholder(ph)


def main():
    text = MD.read_text(encoding="utf-8")
    slides = parse_slides(text)
    prs = Presentation(str(TEMPLATE.resolve()))
    for s in slides:
        heading = s["heading"]
        if "Cover" in heading:
            add_title_slide(prs, s["title"], s["subtitle"], s["date"])
            continue
        if "Contents" in heading:
            bullets = [f"{c[0]}  {c[1]}" for c in s["contents"]] if s["contents"] else s["bullets"]
            slide = add_bullets_slide(prs, s["title"], bullets)
        elif "Thank_you" in heading:
            bullets = []
            if s["contact"]:
                bullets.append(s["contact"])
            if s["closing"]:
                bullets.append(s["closing"])
            if s["bullets"]:
                bullets = s["bullets"] + bullets
            slide = add_bullets_slide(prs, s["title"], bullets)
        elif s["lr_cards"]:
            cards = [[name, body] for name, body in s["lr_cards"]]
            slide = add_card_slide(prs, s["title"], cards)
        elif s["cards"]:
            slide = add_card_slide(prs, s["title"], s["cards"])
        else:
            slide = add_bullets_slide(prs, s["title"], s["bullets"])
        ensure_footer(slide)
    prs.save(str(OUT.resolve()))
    print(f"wrote {OUT} ({len(prs.slides)} slides) from {MD.name}")


if __name__ == "__main__":
    main()