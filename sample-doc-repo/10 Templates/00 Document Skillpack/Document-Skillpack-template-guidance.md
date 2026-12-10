# Document Skillpack template — guidance

## Palette
- Background gradient: #0B1220 -> #1E3A5F (vertical, two-tone dark)
- Text: #F8FAFC (primary), #CBD5E1 (secondary)
- Accent 1: #3B82F6 (blue)
- Accent 2: #06B6D4 (cyan)
- Accent 3: #8B5CF6 (violet)
- Accent 4: #10B981 (emerald)
- Accent 5: #F59E0B (amber)
- Accent 6: #F43F5E (rose)
- Scheme: dark (dk1/lt1 swapped)

## Typography
- Title: Calibri ~35pt bold
- Body: Calibri ~26pt (scaling down through ~10pt for nested levels)
- Slide size: 16:9 (13.333in x 7.5in)
- Title, subtitle and section-name placeholders are left-aligned on every layout.

## Layouts (from Office default template)
1. Title Slide — title + subtitle placeholders.
2. Title and Content — title + body placeholder; supports bullets.
3. Section Header — section divider.
4. Two Content — two-column body placeholders.
5. Comparison — two-column with headings.
6. Title Only — title only.
7. Blank — empty canvas.
8. Content with Caption — content + caption.
9. Picture with Caption — picture + caption.
10. Title and Vertical Text — vertical text layout.
11. Title and Vertical Title and Text — vertical title + text.

## Master furniture
- Footer placeholder and slide-number field on the master (fixed; do not retype).
- Every layout now carries a section-name eyebrow placeholder (idx 100, small caps) and a
  subtitle placeholder (type 4) in addition to its title, so any slide can carry an
  eyebrow plus a one-line claim without dropping to a multi-column layout.
- Background: two-tone dark gradient (#0B1220 -> #1E3A5F).

## Multi-column layouts (new)

Eight denser layouts for comparison and multi-point content. Each has a small-caps
section-name eyebrow, optional title and/or description, and 2 or 3 body columns.

Naming: `<n>Col <T|NT> <D|ND>` where `T` = title present, `NT` = no title,
`D` = description (subtitle) present, `ND` = no description.

| Layout | Columns | Title | Description | Use when |
|---|---|---|---|---|
| `2Col T D` | 2 | yes | yes | Titled slide with a one-line claim and two parallel points |
| `2Col T ND` | 2 | yes | no | Titled slide with two parallel points |
| `2Col NT D` | 2 | no | yes | Description-led slide with two parallel points |
| `2Col NT ND` | 2 | no | no | Dense two-column content under an eyebrow only |
| `3Col T D` | 3 | yes | yes | Titled slide with a claim and three parallel points |
| `3Col T ND` | 3 | yes | no | Titled slide with three parallel points |
| `3Col NT D` | 3 | no | yes | Description-led slide with three parallel points |
| `3Col NT ND` | 3 | no | no | Dense three-column content under an eyebrow only |

### Geometry (16:9, inches)

- Slide: 13.333 × 7.5. Content area: 9.0 wide × 4.95 high, origin (0.5, 1.75).
- Section name (idx 100, small caps): (0.5, 0.05) 9.0 × 0.25 — 10pt.
- Title (idx title): (0.5, 0.3) 9.0 × 1.25 — 20pt (inherits master title geometry).
- Description/subtitle:
  - with title: (0.5, 1.5) 9.0 × 0.25 — 14pt.
  - without title: (0.5, 0.35) 9.0 × 0.4 — 14pt.
- Each column has two proportional placeholders with a 0.1in gap:
  - Content title (idx 4/5/6): top 1.75, height 0.5 — 14pt (optional; leave empty if unused).
  - Content (idx 1/2/3): top 2.35, height 4.35 — 12pt.
  - 2 columns: 4.35 wide each, 0.3 gutter → x = 0.5 and 5.15.
  - 3 columns: 2.80 wide each, 0.3 gutter → x = 0.5, 3.6 and 6.7.
- Footer, date and slide number: fixed master furniture at y = 6.95 (do not retype).

### Usage

- Select by name in python-pptx:
  `layout = next(l for l in prs.slide_layouts if l.name == "3Col T D")`
- Fill placeholders by type: title (type 1), subtitle (type 4), body (type 2)
  for both content titles (idx 4/5/6) and content (idx 1/2/3), plus the
  section-name object placeholder (idx 100). Leave footer/date/slide number to
  the master. Content titles are optional — leave them empty if a column needs no
  heading.
- Keep each column to a short heading plus 3-5 short bullets; these layouts are for
  parallel points, not long prose. One idea per column.
- Do not resize or move the placeholders in the template; build on the measured grid.
- Placeholders are set to inherit theme fonts; keep type at or above the template
  body size (do not shrink to fit).

## Card slides (builder-drawn)

The explainer deck (`20 Working materials/01 Present Skillpack/Using-the-Consulting-Pack.pptx`)
draws rounded gradient cards on the `Title Only` layout (layout 5) rather than using a
card layout in the template. Each card carries a Feather icon in a black circle with a
white ring, a 12pt bold white title and 10pt slate body. Columns are computed from the
card count (1/2/3/4), with a 0.2in gap and a 1.3in top. Card height is estimated from
wrapped text and then expanded to fill the available slide height (capped at 3.0in) so
cards read as panels rather than strips. See `build_deck.py` (`draw_card`, `add_card_slide`)
and the `ICON_MAP` table for the icon-per-title mapping.

## Layout selection in code

- Template layouts are indexed 0-18 in `Document-Skillpack-editable.pptx` / `.potx`.
- Indices 0-10 are the Office defaults (Title Slide, Title and Content, Section Header,
  Two Content, Comparison, Title Only, Blank, Content with Caption, Picture with Caption,
  Title and Vertical Text, Vertical Title and Text).
- Indices 11-18 are the multi-column layouts listed above.
- Prefer selecting by `layout.name` rather than index; names are stable, indices are not.

## Icon assets
- Folder: `assets/icon-pack/`
- Browse: `assets/icon-pack/gallery.html`
- Includes sample icons (Document Skillpack) and Feather icons (MIT) under `assets/icon-pack/feather/`.
- Naming: `<name>.svg` (editable) + `<name>.png` (fallback).

## Best practices (researched)
- Ship ~15-20 distinct layouts covering real slide scenarios; keep them under one Slide Master.
- Use typed placeholders (Title, Content, Picture, Chart) instead of loose text boxes; set placeholders to "Do not Autofit".
- Put logos/brand elements in placeholders, not flat on the master.
- Centralize approved icons in a searchable library with consistent style (outline or filled, 48-64px) recolored to theme.
- Cap text at ~4 bullets per slide (~4 units each), minimum 18pt body, 28-36pt titles; leave 15-20% empty space.
- Provide sample slides at light/medium/heavy text densities with speaker notes for AI-readiness.
- Keep templates under ~5MB; deploy via Organizational Asset Library.

## Usage
- Start from `Document-Skillpack.potx` (or the editable twin).
- Copy into `20 Working materials/00 Document Skillpack/` before editing.
- Keep template files in `10 Templates/` read-only.
