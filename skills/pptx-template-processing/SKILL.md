---
name: pptx-template-processing
description: Use when turning a PowerPoint demo deck into a reusable template pack — stripping the demo slides into a clean .potx plus an editable .pptx twin, writing a template-usage/layout descriptor, and extracting icon and brand assets into a browsable library. Covers documenting a template's layouts, palette, fonts and placeholders from its XML, extracting icons from an icon deck into SVG/PNG assets, deploying or packaging the resulting template folder, and composing or reviewing slides on a template — kicker/eyebrow placement, icon size and colour, grid, spacing and density — even when the user does not say "POTX" or "descriptor".
---

# PPTX Template Processing

> Consulting skills reference: [gpapp/consultant-skills](https://github.com/gpapp/consultant-skills).

Build a reusable template pack from a source PowerPoint deck. The pack has three parts that belong together: a `.potx` template (the thing people start from), a descriptor/guidance document (the thing that tells them how to use it without guessing), and extracted icon/brand assets (the reusable art). Keep the source `.pptx` untouched; every derived file is regenerated from it.

## When to use

- A demo/showcase `.pptx` needs to become a clean `.potx` template.
- A template needs a layout/usage descriptor so authors pick the right layout instead of redrawing pages.
- An icon deck needs to become an asset library (SVG + PNG) that slides can reference by name.
- A template pack needs to be deployed / indexed in a templates folder.
- Slides are being composed on a template and the placement rules matter (kickers, icons, grid, spacing) — see section 4.

## Outputs (the pack)

| Output | Purpose | Typical location |
|---|---|---|
| `<name>.potx` | The template to start from (master + layouts, no demo slides) | templates folder |
| `<name>-template-guidance.md` | Descriptor: palette, type, master furniture, every layout with placeholder geometry, selection rules | templates folder |
| `assets/<icon-pack>/` | Icon library: SVG + PNG per icon, `index.csv`, `gallery.html`, contact sheets, README | `assets/` |
| `assets/<brand>/` | Logos/phase/disclaimer marks as EMF + PNG | `assets/` |
| `README.md` | Entry point that indexes the pack and the "start a deck" steps | templates folder |

Never edit the source `.pptx` / icon deck. Copy/move the originals into place; regenerate derived files from them.

## Agent use

This skill is designed to be run as a self-contained agent. Give the agent: the source deck path(s), the target templates/assets folders, the Python executable/environment to use for document work, and any workspace conventions (where plans/tasks/memory live). The agent should return the artefact paths, the validation/open-check result, and any facts that could not be verified.

## 1. Create the POTX from a PPTX

The goal is a real template file, not a deck with slides deleted by hand. Deleting by hand leaves slide media, stale metadata, and the wrong content type.

**Recipe** (script: `scripts/build_potx.py` — run with a Python that has `python-pptx`):

1. Open the source with `python-pptx` and drop every slide (remove the `sldId` and drop its relationship). Keep masters, layouts, theme, notes master, and media referenced by layouts/masters.
2. Remove any `sectionLst` from `ppt/presentation.xml`. Sections reference slide ids; leaving them behind makes PowerPoint offer to repair the file. (No sections, nothing to do.)
3. Rewrite `[Content_Types].xml`: `application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml` → `...presentationml.template.main+xml`. This is what makes PowerPoint treat the file as a template.
4. Reset `docProps/app.xml`: `Slides=0`, `Notes=0`, `Words=0`, `Paragraphs=0`, `HiddenSlides=0`, `MMClips=0`; `HeadingPairs` = Theme (1) + Slide Titles (0); `TitlesOfParts` = the single theme/master name; `Template` = the potx filename; `AppVersion=16.0000`. Resetting matters because stale counts/titles make PowerPoint and explorers report phantom slides.
5. Set `docProps/core.xml` `dc:title` to a human name for the template. Keep creator/timestamps/thumbnail (the thumbnail gives Explorer a preview) unless asked to scrub them.
6. Save as `.potx`.

```powershell
python .opencode/skills/pptx-template-processing/scripts/build_potx.py `
  --src "<templates>/<source>.pptx" `
  --dst "<templates>/<template>.potx" `
  --title "<Template title>"
```

**Also emit the editable twin** with `--also-pptx <path>`. The same pass writes the slide-free package a second time with the content type left as `presentation.main+xml`, so you get a `.pptx` that opens straight into edit mode and that python-pptx can read. Do this when people will copy the file to start a deck: a `.potx` protects itself from accidental overwrite but forces every scripted consumer to copy-and-flip, so shipping both — generated together, never hand-edited — is usually the pragmatic answer. Do not let one format go stale against the other.

```powershell
python .opencode/skills/pptx-template-processing/scripts/build_potx.py `
  --src "<templates>/<source>.pptx" `
  --dst "<templates>/<template>.potx" `
  --title "<Template title>" `
  --also-pptx "<templates>/<template>-editable.pptx"
```

**Validate** (script: `scripts/validate_potx.py`): 0 broken relationship targets, 0 undeclared parts, 0 overrides without a part, 0 slide parts / 0 `sldId` entries, expected layout/master counts, only the media the layouts actually reference, `template.main+xml` content type, and app metadata showing 0 slides.

```powershell
python .opencode/skills/pptx-template-processing/scripts/validate_potx.py "<templates>/<template>.potx"
```

**Open-check in PowerPoint (Windows, definitive).** `soffice` may be absent; COM is the reliable check on a machine with Office installed. PowerShell 5.1 works (`pwsh` may not exist):

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$ppt = New-Object -ComObject PowerPoint.Application; $ppt.DisplayAlerts = 1; ^
   $p = $ppt.Presentations.Open('<full-path-to-potx>', $true, $false, $false); ^
   Write-Host ('slides=' + $p.Slides.Count + ' designs=' + $p.Designs.Count + ' layouts=' + $p.Designs[1].SlideMaster.CustomLayouts.Count); ^
   $p.Close(); $ppt.Quit()"
```

Confirm: 0 slides, expected design/layout counts, no repair prompt.

**Caveats**
- `python-pptx` cannot open a `.potx` (it rejects `template.main+xml`). To inspect a potx with python-pptx, copy to a temp `.pptx` and flip the content type back. The `--also-pptx` twin avoids this entirely.
- Do not remove `notesMaster` / layout-master rels that the package expects; only remove slide parts and their rels/ids.
- `validate_potx.py` only understands the `.potx`. Check the `--also-pptx` twin by opening it with python-pptx (0 slides, expected layout count) and in PowerPoint (no repair) — same expectations, different probe.

## 2. Build the descriptor / guidance document

The descriptor is the source of truth for *how to use the template*. It must be grounded in the template's actual XML, not in how the demo slides look. Read facts; don't guess.

**Where it lives:** next to the template (e.g. `<name>-template-guidance.md`). Model the structure on an existing good descriptor in the workspace if one exists.

### How to extract facts

Use python-pptx for the easy facts and `lxml` over the PPTX zip for the precise ones. Useful inspections (all reproducible as small scripts):
- **Identity:** slide size (`prs.slide_width/height`), master count, layout count, demo slide count, theme name/fonts (`ppt/theme/theme1.xml` `a:fontScheme`), theme colours (`a:clrScheme`).
- **Master furniture:** iterate master shapes for placeholders/pictures/textboxes with positions (`a:xfrm a:off/a:ext`, EMU/914400 = inches) and text.
- **Per-layout reference (the core table):** for every `slideLayoutN.xml` list placeholder shapes (`p:nvPr/p:ph`), their type (`title/ctrTitle/subTitle/body/pic/ftr/dt/sldNum/...`), idx, and `a:xfrm` position/size. Also note non-placeholder shapes that define the layout (panels, arrows, decorative pics) — authors need to know what is baked in.
- **Surfaces/backgrounds:** `p:cSld/p:bg` per layout — solid fill (`a:srgbClr`/scheme) or image (`a:blip`). Record the actual colour/image, then derive the readable text colour from the real background (bright artwork can require dark text). Do not assume a dark template means white text everywhere.
- **Type scale:** layout/master `p:txStyles` and placeholder `a:lstStyle` / `a:rPr` sizes (`sz` is hundredths of a point), fonts (`+mj-lt`/`+mn-lt`/typeface), bold.
- **Charts:** slides with `p:graphicFrame` containing a chart relationship; read chart title and chart type.
- **Hand-built demo slides:** slides whose meaning is not captured by a layout (timelines, phase diagrams, disclaimer composition) — record positions/sizes so the descriptor can explain how to rebuild them.

### Sections the descriptor should contain

1. **Header** — template-to-start-from (`.potx`), reference deck (`.pptx`), icon library path, brand assets path, slide size, date analysed.
2. **What the file actually is** — master count, layout count, demo-slide count; start from the potx or copy the pptx and delete demo slides; warn that demo slides carry placeholder text.
3. **Colour palette** — primary accents (with role), extended chart-only palette (separately labelled so it is not used as brand accents), gradient definition and its constraint. Source from the deck's own palette slide when present; confirm against theme XML. Record the cover/title background options the template offers and state the preferred one: where a template offers both bright artwork and dark coloured artwork, **dark coloured artwork (near-black with a soft colour glow) behind light/white type is preferred** for covers — bright artwork forces dark type and reads as a different deck — unless the client brand guide says otherwise.
4. **Fonts and type scale** — theme major/minor; a table of element → size/weight/face/notes (cover, section header, content title, eyebrow, lead, body, footnote, footer). Be precise; read the actual values.
5. **Master furniture** — every persistent element with position/size and whether it is fixed text or a field (slide number). Call out zero-size helper shapes so nobody "fixes" them.
6. **How the layouts are organised** — naming patterns, then a **Surfaces** subsection (the real surface→text-colour mapping), then **baked-in imagery/panels/decoration** (fixed pictures that are NOT placeholders; panel shapes that explain off-margin text slots).
7. **Layout reference (all layouts)** — one row per layout: number, name, and every placeholder with `TYPE x,y · w×h` (inches). This is the table authors use instead of eyeballing. Mark inherited/master slots explicitly.
8. **Layout selection guide** — "what the slide has to do → use this layout" table. Resolve ambiguous names (a layout named for a case study but with no picture placeholder is not the one for a case-study photo).
9. **Content area and safe margins** — a small coordinate map (usable area, margins, title/eyebrow/content bands). If the template leaves a header or footer band free, name it as the only place an optional section progression bar (≤6 sections, marking the current section on non-separator slides) may sit — outside the content, never pushing the body down.
10. **Icon library** — where it lives, how to browse (`gallery.html` / `index.csv` / contact sheets), how to insert (prefer SVG, PNG fallback), sizing, and the colour-variant rule: **prefer coloured/gradient variants where the library provides them** (white/black are surface-matched fallbacks; record which categories are monochrome-only, because a coloured assignment may need a glyph from a neighbouring category). Record the card treatment this template's decks should use: circled icons (filled circle whose fill the icon contrasts, or outline-only margin ring; Ø ≈1.5× icon, one treatment per deck), the **standard card** (small circled icon top-left, heading beside it, body full width; grids of 3+) versus the **alternate/feature card** (larger icon left in a larger circle, title and content padded right of the icon column; 1–3 cards, key statements, explainer/how-to panels — never in dense grids), and the card-background treatment (flat neutral, solid theme colour, or darkened theme gradient; the circle fill must contrast both card and glyph — thin coloured outlines read best on black fill with a white ring on dark gradient cards, light circles only for dark/solid glyphs). Note also the thickening route for faint glyphs: add a stroke in the SVG path's own fill (≈1.5–2 units on an 80-unit viewBox) and embed as `svgBlip` with a dilated PNG fallback. Link the brand-asset folder.
11. **Charts** — which demo slide shows which chart type (and how many), with the palette rule.
12. **Hand-built elements** — anything with no layout (phase diagram, disclaimer composition): give coordinates/order and the asset names.
13. **Building a deck** — the concrete start-from-potx steps (and the "copy the pptx and delete slides" alternative). Mention the gotcha: opening a potx may open it for edit; save the new deck as `.pptx` in the working folder.
14. **Key rules** — short, opinionated, grounded in the real traps (don't hard-code fonts; don't recolour a layout to fake a different surface; baked-in sample photos; fixed footer; delete demo text; icons by concept not clip-art).

### Verification pass

Re-read the descriptor against the XML for the claims that are easy to get wrong: font sizes (eyebrow/body/title), which layouts are light/bright/dark, which "photo" layouts actually have a picture *placeholder* vs a baked-in picture, fixed footer text, chart slide numbers, and the slide that contains each hand-built composition. Also verify the icon library's colour buckets per category before writing any "prefer coloured" rule — some categories exist only in white/black, and a descriptor that promises coloured glyphs there sends authors hunting for files that do not exist. Fix the doc, not the template.

## 3. Extract icons and store as assets

Two kinds of art, stored separately because they are used differently:

### A. Icon deck → browsable library (`assets/<icon-pack>/`)

Source: an icon `.pptx` where each icon is a `<p:pic>` carrying a PNG `a:blip` and an `asvg:svgBlip` SVG.

**What to extract per icon** (script: `scripts/extract_icons.py`):
- the SVG bytes (editable, preferred) and the PNG bytes (fallback) — keep both, same basename.
- metadata: category (slide title / first text), source slide, grid row/col, position/size in inches, mean colour and spread.

**Naming / dedupe** (this is what makes the library usable):
- Group colour variants of the same drawing under one number. Hash the SVG path data (`d` attributes) with colour ignored so colour variants of one glyph collapse to one group.
- File name: `<NN>_<colour>.svg|png` where `NN` is the group number within the category and `colour` is a bucket derived from the opaque PNG pixels (`white`, `black`, `blue`, `cyan`, `violet`, `mint`, `grey`, `multi`). The bucket is a finding aid, not a recolour instruction.
- Slugify category folder names (`&`→`and`, `/`→`-`, lowercase). Merge obvious duplicate category names.
- Skip exact duplicate files (same category + same PNG hash).

**Also emit:**
- `index.csv` — one row per file: `category,asset,source_slide,grid_row,grid_col,x_in,y_in,w_in,h_in,colour,mean_hex,colour_spread,formats`.
- `gallery.html` — every icon visible, filterable by name (script: `scripts/build_icon_gallery.py`).
- `_contact-sheets/<category>.png` — one labelled sheet per category for quick scanning.
- `README.md` — how it's organised, how to pick/insert an icon, the category table.
- `emf/` + `emf/index.csv` for any EMF media referenced by the deck (logos/marks), kept separate from the grid icons.

```powershell
python .opencode/skills/pptx-template-processing/scripts/extract_icons.py `
  --src "<templates>/<icon-deck>.pptx" --out "<templates>/assets/<icon-pack>"
python .opencode/skills/pptx-template-processing/scripts/build_icon_gallery.py `
  --icons "<templates>/assets/<icon-pack>"
```

### B. Brand marks → `assets/<brand>/`

Logos, disclaimer marks, and phase/approach icons are few, named, and reused by role (not browsed as a grid). Copy them as **EMF + PNG** into a small brand folder with role-based names. Record provenance (which template/media they came from) in the working memory or a small manifest; confirm a mark's meaning visually in PowerPoint when the filename is not descriptive.

## 4. Authoring rules for slides built on the template

The descriptor says what this template contains. These are the conventions that hold for **any** deck built on **any** template — measure the template, then apply them. Full version: `references/pptx-layout-conventions.md` (read it before composing or reviewing slides; it covers kickers, titles, body, icons, imagery, charts, contrast, density, furniture, section progression, spacing and a pre-flight checklist).

The rules that change output the most:

- **Measure the grid first, from the layout** — left margin, content top, body left edge, right margin, content bottom, gutter. Everything is placed on those six numbers, never eyeballed from the demo slides.
- **Kicker = exception flag, not a label.** Reserve it for something the reader must not miss — a risk, a decision needed, a status change, a caveat. Rare by definition: if every page carries one, none is exceptional. Never a repeated section label, never a restatement of the title, never a callout box. 2–5 words, ~40–50% of title size, one theme colour, at most one per slide, same left edge as the title, in a placeholder rather than a loose text box.
- **Titles stay short; the claim goes in the sub-head.** Titles are 2–6 word noun phrases, at the same y across slides of the same type. The argument sits in the one-line sub-head; when it needs more room, add a full-width context block between the sub-head and the content. If it doesn't fit, shorten the words — never shrink the type or push the body down.
- **Icons are measured, not nudged.** Three bands (0.25–0.45 in inline, 0.4–0.7 in cards, 0.8–1.2 in hero), one band per slide, every icon in a row exactly the same size. Align inline icons to the cap height of the first text line, card icons to a consistent inset. Use the variant built for the surface — and where the library offers a coloured/gradient variant, **prefer it**: coloured glyphs read as designed marks, while white/black are surface-matched fallbacks for categories that have no coloured version. Never hand-tint one icon to match. One drawing family per deck, one meaning per glyph. Where cards carry icons, circle them: a filled circle in a theme colour different from the card (icon variant chosen to contrast the *fill*), or an outline-only ring used purely as a margin — diameter ≈1.5× the icon, one treatment deck-wide, circle drawn first with the icon centred on it.
- **Two card patterns, one per slide.** Standard card: small circled icon top-left, heading beside it, body at full card width — for grids of three or more and dense slides. Alternate (feature) card: larger icon (0.65–0.9 in) on the left in a larger circle, title and content padded to the right of the icon column (icon column + ≈0.3 in gap, 0.3–0.35 in padding) for more impact — for one to three cards, key statements, explainer/how-to panels and agents/services pairs. Never force the feature pattern into a dense grid; its text column is too narrow there. Measure feature-card height from the wrapped text at the reduced width.
- **Hierarchy by size and weight, not colour.** Accent for about a tenth of the page, on the one thing that should be seen; extended chart palettes stay in charts.
- **Density:** one idea per slide, 45–75 characters per line, ~6 bullets maximum, whitespace treated as an element. Cut or split rather than reduce type below the template's body size.
- **Write presentation-ready sentences.** Default to full sentences a presenter can speak from — never to telegraphic fragments adopted as a brevity style. There is no brevity directive unless the user sets one; the only standing constraints are the template's geometry/type sizes and the short-title rule above (the argument lives in the sub-head, card heading and body, at full length). If geometry genuinely forces a cut, call that out to the user instead of silently thinning the copy.
- **Dark coloured cover first.** Where the template offers both bright and dark coloured artwork for a cover/title, put the title on the dark coloured artwork (near-black with a soft colour glow) in light/white type; use the bright artwork (which forces dark type) only where a layout requires it or the brand guide demands it.
- **Keep the content record in sync.** If the deck or topic carries a content-record document (slide-by-slide copy in Markdown), update it paragraph-for-paragraph in the same change as the builder — parity between record and deck is a requirement, not a nicety, and a stale record is how deleted slides and superseded wording come back.
- **Render, view, iterate.** Export slide PNGs (PowerPoint COM where LibreOffice is absent), actually view them, and fix what is visible: card heights measured from wrapped text (hyphen-aware — long one-token headings wrap at hyphens in PowerPoint), headings left-aligned beside their icons, no empty card bottoms. Fit-check ratios are the quantitative check; the rendered slide is the ground truth, and the user's visual report outranks both.
- **Furniture from the master** — footer, logo, slide number are never retyped or repositioned by hand.
- **Section progression is optional, and capped at six.** A chevron bar marks the current section on every content slide — never on a cover, agenda, divider, quote or closing page. Chevrons only where sections run in sequence; plain segments when they are parallel. It sits in the header or footer band, outside the content, and never pushes the body down — if neither band has room, drop the bar rather than shrink the page. It needs one- or two-word section names used identically on the bar, the agenda and the divider, so the decision comes before the agenda is written, and the agenda and divider pages have to be built to match it because generic templates do not ship a chevron bar.

When a template contradicts one of these (a kicker smaller than body text, a title that shifts between layouts, icons at three sizes in one row), follow the template for output and record the deviation in the descriptor — otherwise the next author reads it as a mistake and "fixes" it.

## 5. Deploy / index the pack

- Put the `.potx`, the editable `.pptx` twin, the reference deck `.pptx`, the descriptor, and `assets/` under the templates folder. Add a templates `README.md` that indexes the pack, gives the "start a deck" steps, maps questions to descriptor sections, and lists the traps.
- Update the plan-of-record / tasks log (done, dated, artefact path). Record established facts and open questions in working memory; keep an older layout inventory only as a pointer marked *Superseded*.
- The descriptor and the icon library are derived — when the source template changes, regenerate; do not hand-patch the generated library.

## Common mistakes

- **Hand-deleting slides and calling it a template.** Wrong content type, stale app metadata, orphaned media. Build the potx by recipe.
- **Describing what the demo *looks like* instead of what the layout *is*.** Read layout XML; demo slides contain manual overrides.
- **Assuming a dark template means white text everywhere.** Map surfaces from `p:bg`; bright artwork can require dark text.
- **Counting a baked-in picture as a picture placeholder.** Check for `p:nvPr/p:ph type="pic"`; a plain `p:pic` is fixed art.
- **Merging icon sources or dropping the SVG.** One source per origin; keep SVG (editable) + PNG (fallback) together.
- **Guessing font sizes / positions.** Read `sz`, `a:off`, `a:ext`. Small errors break the point of the descriptor.
- **Editing source templates in place.** Copy into working materials; regenerate derived files.
- **Using `python-pptx` to open the `.potx`.** It can't; flip content type to a temp `.pptx` for inspection.
- **Trusting a "no errors" save.** Run the package validator and a real PowerPoint open check.
- **Treating the conventions as harder than the template.** They fill gaps; where the template is explicit, the template wins — and the deviation gets documented, not silently corrected.
- **Kicker used as a section label.** Repeating the same strip on every page to say where you are spends the one device meant to mark an exception; a kicker most slides do not need is decoration, and the slide that genuinely needs flagging goes unnoticed.
- **Icons sized by eye.** One band per slide, identical size per row, optical alignment to the first text line — otherwise a tidy grid reads as hand-placed.
- **Writing the argument into the title.** A sentence-long headline grows the type, pushes the body down and does the sub-head's job badly. Short title, claim in the sub-head, longer context in a full-width block above the content.
- **Circling one icon, or mixing circle treatments.** A ring around a single glyph in a row, or filled circles beside outline-only ones, reads as an accident. One circle treatment per deck — filled theme-colour circle (icon contrasting the fill) or outline-only margin ring — at one diameter ratio (≈1.5× the icon), everywhere.
- **Feature card forced into a dense grid.** The large left icon column leaves too little width for the text beside it. Reserve the alternate card (large icon left, padded title and content right) for one-to-three-card slides, key statements and explainer/how-to panels; dense grids of four or more stay on the standard card.
- **Shrinking type to fit.** Rewrite shorter or split the slide; type below the template's body size is the one compromise a reader always notices.
- **A progression bar with more than six sections.** The labels stop being readable, so the bar stops being navigation. Drop it, group the sections, or leave wayfinding to the dividers — and never let the bar push the content down to make room.
- **Telegraphic copy by default.** Fragments that only the author can expand force the presenter to improvise the actual message. Write full sentences; if template geometry forces a cut, say so rather than presenting the thinned copy as a style.
- **White icons and bright covers by habit.** Reaching for the white variant (or the bright cyan cover artwork) when the library/template offers coloured glyphs and dark coloured art makes a deck look monochrome and re-drawn. Prefer the coloured variant and the dark coloured title background where they exist; record which categories have no coloured version instead of faking one.
- **Builder edited, content record left stale.** A slide-by-slide Markdown record that lags the deck reintroduces deleted slides and old wording at the next edit. Change both in the same pass and check paragraph-level parity.
- **Shipping on fit-checks alone.** A checker can prove text fits a box; it cannot see a card with 40% empty bottom, a centred heading, or an icon swallowed by its circle. Render, view the PNGs, and iterate — the user's terse visual report ("too much negative space") is data, not taste to argue with.
