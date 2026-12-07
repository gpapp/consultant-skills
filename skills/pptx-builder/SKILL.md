---
name: pptx-builder
description: >-
  Build and modify PowerPoint decks from Markdown using a template-driven
  compiler. Use this whenever the user wants to turn a Markdown description into
  a .pptx, build a deck from a .potx/.pptx template, recreate an existing deck,
  or mentions template-driven slides, deck sources, kickers, card grids,
  chevrons, or WIP deck builds — even when they never say "pptx builder". This
  skill covers both authoring modes, template selection from 10 Templates, the
  verification loop, and safety rules.
---

# PPTX Builder

> Consulting skills reference: [gpapp/consultant-skills](https://github.com/gpapp/consultant-skills).

Build branded PowerPoint decks by **describing them in Markdown**, then compiling
onto a selected `.potx`/`.pptx` template. Slides are drawn fresh from the template;
nothing is copied from an existing slide.

The compiler is bundled with this skill under `scripts/`. The skill is
self-contained: it works from any workspace that has the `10 Templates` folder,
with no dependency on a WIP folder. Use the workspace's Markdown deck files as
sources and the real template as the input.

## Golden rules

- **Engagement content guidance first.** Deck content is governed by the workspace's own
  guidance: `AGENTS.md` at the workspace root, and any deliverable content guidance file it
  names (for example `OWNER-DIRECTION-DELIVERABLE-CONTENT.md`). Read it before planning
  slides and obey it. Where it conflicts with this skill's defaults, the engagement guidance
  wins on content and this skill wins on mechanics.
- **Never write to `99 Published materials`.** It is published output and must
  stay untouched. Generated decks are written relative to the source Markdown.
  The only file you may add under `10 Templates` is the extracted icon assets
  in `10 Templates/assets/icons/` (regenerate with the bundled extractor).
- **Template-first.** Use the master's own cover, chapter, content and dark
  variations. Do not steal or duplicate slides from a finished deck.
- **Icons by concept, one mechanism per deck.** Name an icon by concept
  (`icon: shield`) and let the compiler choose: the template's own line-art PNGs
  (slides 57–62, extracted to `10 Templates/assets/icons/`), a Fluent SVG
  (`graphic: svg` — portable, recolourable, needs the set fetched once), or a
  Segoe glyph chip (`graphic: glyph` — Windows only). Never substitute
  `MSO_SHAPE` glyphs; they read as clip-art beside the template's line work. Never
  mix the two glyph families in one deck: a codepoint draws a different picture in
  each, and `--check` fails it. See `references/icons.md`.
- **Palette tokens, never raw RGB.** Declarative YAML uses names like `DEEP_BLUE`,
  not hex or RGB values. The compiler rejects raw colours.
- **Markdown is the source of truth.** Manual edits to a generated `.pptx` are
  not written back. Rebuild, or use `--patch` if you need to preserve them.

## Template selection

Put .potx or .pptx templates in 10 Templates/. In deck front matter, 	emplate: can be a relative path, absolute path, or a filename resolved from 10 Templates/. --template on the CLI overrides front matter and uses the same resolution.

## Tool at a glance

| Item | Path |
|---|---|
| Compiler (Python package) | `scripts/pptx_builder/` (this skill) |
| Python env | `~/.venvs/BRAIN_<client>` (or active `UV_PROJECT_ENVIRONMENT`) |
| Wrapper | `scripts/build.ps1` (Windows) or `scripts/build.sh` (macOS, Linux) |
| Source templates | `10 Templates/*.potx`, `10 Templates/*.pptx` |
| Design rules | Template guidance in `10 Templates/` (if present) |
| Icon assets | `10 Templates/assets/icons/` (22 extracted PNGs) |
| Icon extractor | `scripts/extract_template_icons.py` (this skill) — regenerate PNGs from the template |
| Icon registry | `scripts/pptx_builder/icons.py` (this skill) — concepts, per-family codepoints, font probing |
| SVG icon set | `assets/icons-svg/` (MIT Fluent set) — `scripts/fetch_fluent_icons.py` |
| Glyph fonts | `Segoe Fluent Icons` / `Segoe MDL2 Assets` — Windows only, probed per codepoint |

Flags: `--source`, `--template`, `--output`, `--dpi`, `--check`, `--build`,
`--patch`, `--render`. The wrapper works from any directory.

## Quick start

```powershell
# From any directory; call the skill's wrapper by absolute path
& "<workspace>/.agents/skills/pptx-builder/scripts/build.ps1" --source deck.md --check
& "<workspace>/.agents/skills/pptx-builder/scripts/build.ps1" --source deck.md --build
& "<workspace>/.agents/skills/pptx-builder/scripts/build.ps1" --source deck.md --render
```

```sh
# macOS / Linux equivalent
"<workspace>/.agents/skills/pptx-builder/scripts/build.sh" --source deck.md --check
"<workspace>/.agents/skills/pptx-builder/scripts/build.sh" --source deck.md --render
```

Both wrappers use `UV_PROJECT_ENVIRONMENT/bin|Scripts/python` when that variable is set, and otherwise the first `python3`/`python` on `PATH`. `--render` additionally requires LibreOffice (`soffice`) and Poppler (`pdftoppm`); `--check` and `--build` do not.

`--source` is resolved against the current directory. `--template` and `--output`
in the deck's front matter are resolved relative to the source Markdown, so a
deck can live anywhere; just set the paths accordingly. `--check` validates only
(fast). `--build` writes the `.pptx` and a sidecar `.sync.json`. `--render` builds,
converts to PDF with LibreOffice, exports PNGs with Poppler, and writes a contact
sheet. Rendering is slow — use it for visual QA, not for every text tweak.

## Authoring a deck

A deck is one Markdown file with YAML front matter and one section per slide:

````markdown
---
deck:
  title: Better data products, faster.
  subtitle: Context layer — business value and demonstration
  date: 9 December 2026
  footer: Your footer text
template: My Template.potx  # filename from 10 Templates/ or a relative/absolute path
output: output/my-deck.pptx
---

## Slide 1 — Cover

```yaml
base: cover
elements: []
title: Better data products, faster.
subtitle: Context layer — business value and demonstration
section: Opening
```
````

Slide numbers must run `1..N` in order. `title`, `subtitle`, `footer`, `section`
and `notes` stay at slide level. Every slide must have **exactly one** of
`layout:` (legacy) or `base:` (declarative).

### Which mode?

- **Declarative v2 (`base:` + `elements:`)** — preferred. Describe a real master
  variation, then place named primitives with explicit geometry and palette
  tokens. Use this for new work and for faithful deck recreation.
- **Legacy (`layout:`)** — eleven fixed layouts plus `composite`. Keep for the
  existing example decks and when a quick standard slide is enough. Both modes
  can coexist in one deck.

See `references/declarative-language.md` for the full v2 schema and
`references/legacy-layouts.md` for the named layouts.

## Verification loop

Never trust `--check` alone — it checks text, not collisions.

1. `./build.ps1 --source <file> --check` — fix hard errors; treat warnings as
   design questions.
2. `./build.ps1 --source <file> --render` — inspect `output/render/<deck>/contact-sheet.png`
   and individual `slide-N.png` files.
3. Look for text crossing card edges, titles wrapping into subtitles, empty
   bands, kicker/footnote collisions, and table rows overlapping.
4. When recreating an existing deck, compare per-slide text coverage and report
   gaps explicitly rather than claiming an exact copy.

## Modifying an existing generated deck

- Small content edits: edit the Markdown, run `--check` then `--build`. A full
  rebuild is fast and is the safe default.
- When a generated `.pptx` has **manual edits you must keep**, use `--patch`.
  It reads the `.sync.json` sidecar, fingerprints each slide, and replaces only
  slides whose Markdown changed. Unchanged slides — including your manual
  edits — survive. Add/delete/reorder are matched by fingerprint; deck metadata
  is patched without redrawing slides.
- `--patch` refuses to run if the sidecar is missing or the template changed;
  do a full `--build` to recover.
- Never hand-edit a generated `.pptx` and expect it to persist through `--build`.

## Common pitfalls

- Quote any YAML scalar containing `: ` (for example a title with a colon).
- Quote table cells containing `?` inside `[...]` flow sequences.
- In declarative mode, `kicker:` and `footnote:` are **elements**, not slide keys.
- Avoid tiny `footnote:` notes at the slide bottom — fold the information into
  the content, a band, or the kicker, or give it a proper block. Footnotes that
  draw at y=6.45 collide with the footer zone.
- Card titles should fit one line; kickers are limited to about 80 characters.
- Panel items fit to the panel height — keep descriptions concise so text does
  not overflow; the compiler shrinks font only so far before clipping.
- `graphic: svg` needs the SVG set on disk (`scripts/fetch_fluent_icons.py`);
  without it `--check` errors and the build falls back to a glyph chip.
- Glyph chips are Windows-only, and one family per deck: `fluent` and `mdl2`
  draw different pictures at the same codepoint.
- Keep content inside x 0.48–12.85 and y 1.51–6.78; the footer zone starts near 7.0.

## Bundled sources

The compiler ships with the skill; sample decks and tests may exist in a
workspace (for example `03 WIP/Deck Builder/`) but are not required — copy
them into your workspace as useful references:

- `deck.md` — 8-slide proof deck (legacy).
- `recreated-deck.md` — 21-slide legacy recreation of the published deck.
- `recreated-declarative.md` — 21-slide declarative recreation.
- `layout-gallery.md` — smoke test of all 11 legacy layouts.
- `declarative-gallery.md` — smoke test of bases and primitives.
- `test_sync.py` — four patch-mode regression tests.

Bundled with the skill:

- `scripts/extract_template_icons.py` — regenerate `10 Templates/assets/icons/*.png`
  from the template's icon pages (run with the Python env; `--out` overrides the target).

Deck sources can live anywhere in the workspace; the compiler reads the template
and writes outputs relative to each source Markdown. Generated outputs are
disposable and can be regenerated with `--build` / `--render`.

## References

- `references/declarative-language.md` — base aliases, element registry, palette
  tokens, geometry anchors, verified icons, YAML rules.
- `references/icons.md` — the template icon library (slides 57–62), grid indexes,
  contrast-circle usage, and how to regenerate icons.
- `references/legacy-layouts.md` — the named layouts and their fields.
- `references/workflow.md` — command details, sync/patch semantics, QA checklist.
