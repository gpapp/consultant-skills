# Declarative v2 language

A slide uses `base:` to select a real master variation, then `elements:` — an
ordered list of primitives — to draw content. Order is z-order: later elements
are drawn on top. Each element may carry an `id:` for diagnostics only.

```yaml
base: title_only
title: The gap is business meaning, not data
subtitle: We know the definition; we cannot yet connect it to the detail.
elements:
  - type: chevron_with_text
    id: stages
    box: [0.48, 1.55, 12.37, 1.02]
    items:
      - label: Analyse
        sub: Google Knowledge Catalog
      - label: Approve
        sub: Erwin
  - type: panel
    box: [0.48, 2.67, 12.37, 1.26]
    panels:
      - header: What we have
        items: [Physical data, Business definitions, Governance]
      - header: What is missing
        items: [Analytical detail, Query logic, Approved models]
  - type: band
    box: [0.48, 5.84, 12.37, 0.46]
    text: Semantic layer links a business term to the data that implements it.
  - type: kicker
    text: The constraint is the process, not the platform.
section: Context
```

`title`, `subtitle`, `footer`, `section` and `notes` remain slide-level.
Top-level `kicker:` and `footnote:` are errors in declarative mode.

## Base aliases

The compiler resolves each alias to a real layout on one of the four masters.
Only the two `*_title_only` bases are clean freeform canvases; other variations
carry template placeholders that are stripped automatically.

| Group | Aliases |
|---|---|
| Cover (master 0, dark) | `cover`, `cover_1` … `cover_6` |
| Chapter (master 1, dark) | `chapter`, `chapter_1` … `chapter_6` |
| Content (master 2, light) | `toc`, `toc_2`, `content_1col`, `content_2col`, `content_3col`, `content_4col`, `two_col_blue`, `two_col_blue_hdr`, `content_2_3`, `content_3_2`, `title_only`, `disclaimer`, `disclaimer_alt` |
| Dark content (master 3) | `dark_toc`, `dark_toc_2`, `dark_1col`, `dark_2col`, `dark_3col`, `dark_4col`, `dark_two_col_blue`, `dark_two_col_blue_hdr`, `dark_2_3`, `dark_3_2`, `dark_title_only`, `dark_disclaimer` |

`title_only` and `dark_title_only` are the freeform bases — use them for
composed slides. Avoid `disclaimer_alt`: it carries vertical group artwork.

Cover bases render title/subtitle/footer into the master placeholders at 40/18/10
pt white. Chapter bases render a 40 pt white title. Content bases draw the title
at 0.48,0.48 (11.30 × 0.51) and the subtitle at 1.08, one line if 112 chars or
fewer, two lines otherwise. A two-line subtitle pushes the body top from 1.55
to 1.86.

## Elements registry

| Type (aliases) | Purpose | Key fields |
|---|---|---|
| `text` / `textbox` | Single text line or short block | `text`, `box`, `size`, `bold`, `color`, `align`, `anchor`, `italic`, `line_spacing` |
| `card` | One card | `cards` (or fields inline), `title`, `description`/`desc`, `fill`, `number`, `badge_color`, `title_color`, `icon`, `graphic`, `family`, `plate`, `valign` |
| `card_grid` / `cards` | Grid of cards | `cards` (list of mappings), `cols`, `gap`, `numbered`, `badge_color`, `title_color`, `graphic`, `family`; per-card `title`, `description`/`desc`, `icon`, `fill` |
| `chevron_with_text` / `chain` | Chevron flow with sub labels | `items` (list with `label`/`text`, `sub`/`description`/`desc`, `date`, `size`), `gap`, `chevron_height` |
| `panel` / `panels` | Two or three rounded panels | `panels` (list) or `items`; per panel `header`, `note`, `items`, `fill`, `numbered`, `badge_color`; element-level `gap` |
| `band` | Full-width statement band | `text`, `fill` (default `MID_BLUE`), `color` (default `WHITE`), `size`, `box` |
| `kicker` | Bottom band above the footer | `text`; optional `box`, `fill`, `color`. Geometry optional — without it, uses the standard bottom band |
| `chip` | Small pill label | `text`, `fill`, `color`, `size`, `bold`, `box` |
| `icon` | One icon on an optional plate | `name` or `icon`, `graphic` (`svg`/`png`/`glyph`), `family` (`fluent`/`mdl2`), `plate` (`rounded`/`circle`), `fill` (plate), `color` (mark), `box` (size = min of width/height) |
| `arrow` | Right arrow | `box` |
| `footnote` | Small footnote | `text`, `has_kicker`. A `box:` is ignored; `has_kicker: true` places it at y=6.10, otherwise y=6.45 |
| `table` | Header band plus one band per row | `columns`, `rows`, `widths`, `bar` (`column`, `max`, `color`), `highlight`, `header_fill`, `header_height`, `row_height`, `box` |

Panel items may be plain strings or `{title, description}` mappings. Multiline
string items (containing a literal `\n`) are rendered smaller and stepped
correctly, so long BUILD/RUN step descriptions can be written as quoted strings.

## Palette tokens

Use these names anywhere a colour is expected. Raw `#RRGGBB`, RGB values and
unknown names are rejected.

`DEEP_BLUE`, `DARK_BLUE`, `MID_BLUE`, `BRIGHT_BLUE`, `LIGHT_BLUE`, `ICE_BLUE`,
`GREY`, `ORANGE`, `RED`, `GREEN`, `BLACK`, `WHITE`.

## Geometry

Supply either `box: [x, y, w, h]` or the aliases `x`/`posX`/`posx`/`left`,
`y`/`posY`/`posy`/`top`, `w`/`width`, `h`/`height`.

Values can be numbers (inches), inch strings (`"2.5"`, `"2.5in"`) or pixel
strings (`"48px"` = 0.5 in at 96 dpi). Named anchors are resolved by the
compiler before drawing:

| Anchor | Value |
|---|---|
| `LEFT` | 0.48 |
| `RIGHT` | 12.85 |
| `CENTER_X` | 6.665 |
| `CONTENT_WIDTH` | 12.37 |
| `BODY_TOP`, `BODY_START` | 1.55 or 1.86 (depending on subtitle lines) |
| `BODY_HEIGHT` | 6.34 − body top |
| `BODY_BOTTOM` | 6.34 |
| `CONTENT_BOTTOM` | 6.78 |
| `TITLE_TOP`, `TITLE_HEIGHT` | 0.48, 0.51 |
| `KICKER_Y`, `KICKER_HEIGHT` | 6.36, 0.46 |

Useful shorthands: full width `[0.48, y, 12.37, h]`; left/right panels
`[0.48, y, 6.06, h]` and `[6.78, y, 6.06, h]`; thirds
`[0.48, y, 4.02, h]`, `[4.66, y, 4.02, h]`, `[8.85, y, 4.02, h]`.

## Icons

An icon is named by **concept**, and the compiler picks the mechanism:

1. `graphic: svg` — a vector from the MIT-licensed Fluent set in
   `assets/icons-svg/`, recoloured with the `color` token and embedded as an
   `svgBlip` with a raster fallback. Renders on Mac and the web. Fetch the set
   once with `scripts/fetch_fluent_icons.py`.
2. the template's own line-art PNG, when the template ships one — the default
   for an icon-bearing template;
3. `graphic: glyph` — a Segoe Fluent Icons or Segoe MDL2 Assets character on a
   plate. Windows only; both fonts are absent from Office for Mac;
4. the legacy `MSO_SHAPE` shape, which exists so older decks still build.

```yaml
- type: icon
  box: [1.0, 1.5, 0.5, 0.5]
  name: shield          # concept or alias — see references/icons.md
  graphic: svg          # svg | png | glyph; omit for the default order
  color: WHITE          # the mark
  fill: DEEP_BLUE       # the plate; omit fill for a bare mark
  plate: rounded        # rounded | circle
```

Concept names include `check`, `warning`, `document`, `person`, `people`,
`lock`, `calendar`, `settings`, `filter`, `compare`, `intake`, `release`,
`record`, `checklist`, `playbook`, `template`, `agent`, `cycle`, `shield`,
`value`, `persona`, `feedback`, `toolbox`, `repair`, `switch`, `devices`,
`target`, `rocket`, `globe`, `star`, `flag`, `link` and `box`, with aliases
such as `governance`, `control`, `risk`, `milestone` and `benefit`.

**One family per deck.** `--check` fails a deck that mixes `fluent` and `mdl2`,
because a codepoint draws a different picture in each family. It also fails an
unknown concept, a requested SVG with no asset on disk, and a codepoint the
installed font does not carry.

Legacy `MSO_SHAPE` names (`GEAR_6`, `FOLDED_CORNER`, `CIRCULAR_ARROW`, …) still
resolve, but only as the last resort — prefer a concept.

Never reference `CYLINDER`, `DATABASE`, `COMPUTER`, `DOCUMENT`, `SEARCH`, `KEY`,
`LOCK` or `PLUS` — they are absent from the installed python-pptx build.

## YAML rules and limits

- Quote any scalar containing `: `. Quote table cells containing `?` inside
  `[...]` flow sequences.
- `elements:` is required even when empty (`elements: []`).
- Hard limits: title 78 chars, subtitle 190, base must resolve, element type must
  exist, colours must be tokens, geometry values must be valid.
- Soft warnings: text 400, band 120, chip 24, kicker 80, footnote 160, card title
  34 / description 190, chevron label 18 / sub 150, panel item 150, table cell 90.
- Section names must be contiguous across slides.
