# Icons — the template icon library

Icons in a template-driven deck are **line-art images from the template**, not PowerPoint
shapes. They live on icon pages **57–62** of
`10 Templates/<template>.potx`.

> The authoritative, full name-by-grid-position index is in
> `10 Templates/<template>-guidance.md` → **Icon Library**. Read that file
> before choosing an icon; this note is the short working reference.

## Sets and colour variants

| Set | Content | Deep Blue | Mid Blue | White |
|---|---|---|---|---|
| **A** | People, places, objects, concepts — 60 icons (10 × 6) | slide 57 | slide 59 | slide 61 |
| **B** | Finance, devices, arrows, marks — 57 icons (10 × 6, last row short) | slide 58 | slide 60 | slide 62 |

Each icon is a `<p:pic>` carrying a PNG (`a:blip/@r:embed`) and an SVG
(`svgBlip`). PIC names are generic (`Grafik N`), so **identify an icon by
grid position (row, column), never by name**.

## Using icons in a deck

- Reference an icon in the deck source with `icon: <name>` on a card. Names are
  the semantic filenames in `10 Templates/assets/icons/` (e.g. `gear`,
  `shield-lock`, `coin-stack`, `trending-up`).
- The compiler (`pptx_builder/primitives.py`, `icon()`) places the extracted PNG on
  a **contrast circle** and sizes it slightly larger than the card title.
- Contrast rule: **ICE_BLUE** plate on white cards, **WHITE** plate on blue/grey
  cards. `ICON_ALIASES` maps legacy shape names (`database`, `flash`, `no`, …)
  onto template icons so older decks keep building.

## Regenerating the icon PNGs

The 22 icons this deck uses are in `10 Templates/assets/icons/`, bundled with
the template. Regenerate them from the template with the extractor in this skill:

```powershell
$py = "$env:USERPROFILE\.venvs\BRAIN_<client>\Scripts\python.exe"
& $py ".agents\skills\pptx-builder\scripts\extract_template_icons.py"
```

The script finds the workspace root by walking up from its own location until
it finds the `10 Templates` folder, so it works from the skill directory.
Use `--out <dir>` to write to a different folder. To add a new icon, add an
entry to `ICON_MAP` with its set (`A` or `B`) and zero-based row-major index,
then rerun.

## Rules

- Never substitute `MSO_SHAPE` glyphs — they read as clip-art beside the
  template's line work.
- Pick the colour variant; do not recolour or restyle the icons.
- Deep Blue on light backgrounds, White only on dark panels.
- Keep the contrast circle so the icon reads on any card fill.
