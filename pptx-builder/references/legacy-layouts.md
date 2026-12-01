# Legacy named layouts

Legacy slides use `layout:` instead of `base:`. Each layout is a fixed recipe
that draws fresh shapes on the template master. These are quick to author but less
flexible than the declarative primitives. Both modes can be mixed in one deck.

Every layout accepts slide-level `title`, `subtitle`, `section` and `notes`.
Common optional keys are `kicker`, `footnote`, `column` and `accent_numbers`.

| Layout | Use it for | Required fields | Optional fields |
|---|---|---|---|
| `cover` | Opening slide | `title`, `subtitle` | `footer` |
| `chapter` | Section divider | `title` | — |
| `statement` | One big number or one sentence | `body` | `value`, `label` |
| `cards` | Parallel points in a row or grid | `cards` | `columns`, `numbered`, `accent_numbers` |
| `two_col` | Two equal panels of bullets | `panels` (exactly 2) | — |
| `bridge` | "What we have / what is missing" plus a connecting band | `left`, `right`, `bridge` | `footnote` |
| `process` | 3–5 stage chevron flow | `steps` | `band` |
| `timeline` | 3–5 dated chevron milestones | `milestones` | — |
| `table` | Comparison or readiness table with optional score bars | `columns`, `rows` | `widths`, `bar`, `highlight`, `band` |
| `agenda` | Numbered agenda rows | `items` | — |
| `metrics` | Three large numbers with labels and notes | `metrics` (3) | — |
| `composite` | Stacked rows of mixed primitives | `rows` | — |

## Notes on the main layouts

- `cards`: `columns` is 2, 3 or 4. Card titles should fit one line (34 char soft
  limit); descriptions should be 2–3 lines (190 char soft limit). Cards are
  auto-sized and vertically centred as a block.
- `bridge`: the strongest layout for a gap or comparison. Each side holds three
  numbered items; the bottom band carries three chips and a caption. Use
  `center_chip` to set the middle chip label.
- `process`: 3–5 chevrons, each with `label`, `system` and `detail`. The optional
  `band` becomes a Mid Blue summary line at the bottom.
- `timeline`: 3–5 milestones. The first is a pentagon, the rest chevrons. `date`
  is Bright Blue bold, `label` white.
- `table`: one rounded header bar plus one rounded band per row. `widths` are
  relative and normalised to content width. `bar` takes `column` and `max`.
- `composite`: stacks `rows`, each of type `cards`, `chain`, `panels`, `chips`,
  `band` or `text`, then scales the stack to fit the body area. Useful when a
  slide needs several regions; the declarative v2 mode is generally better.

## When to prefer declarative v2

Use `base:` + `elements:` when you need explicit control over placement, when
recreating a published slide faithfully, or when you want palette tokens and
built-in icons in the source. Keep `layout:` for the existing proof decks and
simple standard slides.
