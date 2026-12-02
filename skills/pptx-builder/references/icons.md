# Icons — one vocabulary, three sources

Decks name an icon by **concept** (`shield`, `agent`, `check`, …). The compiler
picks the mechanism, and every deck should end up using **one** of them, so the
icons look like each other:

| Mechanism | Looks like | Renders on | Set it with |
|---|---|---|---|
| Template line-art PNG | the template's own line work | any PowerPoint | default on an icon-bearing template |
| Fluent SVG | Microsoft's vector icon set | any PowerPoint, Mac and web | `graphic: svg` |
| Glyph chip | a Segoe font character on a plate | Windows PowerPoint only | `graphic: glyph` |

`--check` warns when a deck mixes mechanisms and **fails** when it mixes glyph
families. See `references/declarative-language.md` → Icons for the element
fields.

## The template icon library

Icons in a template-driven deck are **line-art images from the template**. They live on icon
pages **57–62** of
`10 Templates/<template>.potx`.

> The authoritative, full name-by-grid-position index is in
> `10 Templates/<template>-guidance.md` → **Icon Library**. Read that file
> before choosing an icon; this note is the short working reference.

### Sets and colour variants

| Set | Content | Deep Blue | Mid Blue | White |
|---|---|---|---|---|
| **A** | People, places, objects, concepts — 60 icons (10 × 6) | slide 57 | slide 59 | slide 61 |
| **B** | Finance, devices, arrows, marks — 57 icons (10 × 6, last row short) | slide 58 | slide 60 | slide 62 |

Each icon is a `<p:pic>` carrying a PNG (`a:blip/@r:embed`) and an SVG
(`svgBlip`). PIC names are generic (`Grafik N`), so **identify an icon by
grid position (row, column), never by name**.

### Regenerating the template PNGs

The 22 icons this deck uses are in `10 Templates/assets/icons/`, bundled with
the template. Regenerate them with the extractor in this skill:

```powershell
$py = "$env:USERPROFILE\.venvs\BRAIN_<client>\Scripts\python.exe"
& $py "scripts\extract_template_icons.py"
```

The script finds the workspace root by walking up from its own location until
it finds the `10 Templates` folder. Use `--out <dir>` to write elsewhere. To add
an icon, add an entry to `ICON_MAP` with its set (`A` or `B`) and zero-based
row-major index, then rerun.

## Fluent glyph chips (Windows only)

`graphic: glyph` draws a character from **Segoe Fluent Icons** (`fluent`) or
**Segoe MDL2 Assets** (`mdl2`) on a rounded plate. It needs no assets at all,
which is why it is the fallback on templates that ship no icon library — but
**neither font exists in Office for Mac**, and a deck opened there shows empty
boxes.

The registry lives in `scripts/pptx_builder/icons.py`. Each concept carries its
own codepoint **per family**, and `--check` reads the installed font's `cmap` to
confirm the codepoint is really there before PowerPoint shows a blank.

### Why the two families are not interchangeable

Both fonts fill the Private Use Area, so the same codepoint is always *available*
in both — and always draws something different. Comparing twenty-eight concepts
side by side:

- **No codepoint draws the same picture in both families.** Every pair differs in
  weight, corner radius or detail; the robot is solid in Fluent and outlined in
  MDL2, the authority mark is two solid figures against two outlined ones, the
  calendar uses dots against a grid.
- **Two codepoints change meaning.** `E816` is a diamond-arrow in Fluent and a
  map pin in MDL2; `E8C0` is a window with columns in Fluent and a calendar grid
  in MDL2. Those two are therefore omitted from the glyph registry rather than
  reused.
- The fonts hold 2,036 and 1,833 mapped codepoints respectively.

A deck that mixes the families therefore reads as two different icon styles in
the same pack. That is why the family is a per-deck decision, not a per-slide
one: pick `fluent` or `mdl2`, set it once, and let `--check` hold the line.

### Chip geometry

`glyph_chip()` in `primitives.py` draws a plate (`rounded` at 24% radius, or
`circle`) filled with `fill`, then a centred run at 52% of the chip width in
`color`. The run carries the family in `a:latin`, `a:ea` **and** `a:cs`: without
the East-Asian and complex-script slots a Private Use Area codepoint can fall
back to a text font and draw as a box.

## The SVG set (portable)

`graphic: svg` embeds a real vector icon, so it survives a Mac, the web viewer
and any future font substitution — and unlike a glyph it can be **recoloured**,
which is how one asset serves a light card and a dark band.

The SVGs come from [`@fluentui/svg-icons`](https://www.npmjs.com/package/@fluentui/svg-icons)
(MIT), part of `microsoft/fluentui-system-icons`. Fetch them once:

```powershell
$py = "$env:USERPROFILE\.venvs\BRAIN_<client>\Scripts\python.exe"
& $py "scripts\fetch_fluent_icons.py"          # add --check to report only
```

Files land in `pptx-builder/assets/icons-svg/` beside this skill, with the MIT
licence. A workspace can override any icon by dropping a same-named SVG in
`10 Templates/assets/icons-svg/`, which is searched first.

### How the embedding works

python-pptx cannot read SVG — Pillow has no SVG decoder — so the picture is
written by hand in `svg_picture.py`: a normal `a:blip` carries a PNG rendered
from the same markup for older clients, and an `asvg:svgBlip` inside `a:extLst`
points at the vector part. PowerPoint 2016 and later render the vector; anything
older renders the bitmap, so the icon is never blank.

**Do not extract outlines from the Segoe fonts.** They are Microsoft font
software: usable on a licensed Windows machine, not redistributable, and
extracting their glyphs into a repository is a licensing problem rather than a
technical one. The MIT Fluent set exists precisely so that nobody has to.

## Rules

- **One mechanism and one glyph family per deck.** `--check` enforces the
  family and warns on the mechanism.
- **Concept, not picture.** Write `icon: shield`, not a codepoint or a filename.
- **Never substitute `MSO_SHAPE` glyphs** on an icon-bearing template — they read
  as clip-art beside the template's line work. The shape path survives only so
  older decks keep building.
- **Pick the colour variant; do not restyle.** Deep Blue on light backgrounds,
  White only on dark panels. SVG assets are the exception: recolouring them with
  a palette token is the point.
- **Keep the contrast plate** so the icon reads on any card fill.
- **Quote the source, not the surface.** If a slide needs to explain where an
  icon came from, that belongs in the speaker notes.
