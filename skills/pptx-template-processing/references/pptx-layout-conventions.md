# Slide composition conventions

Working conventions for composing slides on **any** corporate template. They are defaults, not laws: where the template speaks, the template wins. Use this document two ways — as the rulebook while placing elements, and as a checklist when a template's own geometry looks arbitrary (document the deviation in the descriptor instead of "correcting" it in a deck).

Everything here is relational. Nothing assumes a particular design system, brand colour, font or page size — measure the template, then apply these relationships to what you measured.

## Contents

1. Read the grid before placing anything
2. The vertical stack
3. Kickers (eyebrows)
4. Titles
5. Body text
6. Icons
7. Imagery
8. Charts
9. Colour and contrast
10. Density and rhythm
11. Furniture
12. Section progression bars (optional)
13. Spacing metrics
14. Deriving defaults from a template
15. Pre-flight checklist

---

## 1. Read the grid before placing anything

Measure these six numbers from the layout, not from the demo slides:

- **left margin** — left edge of the title placeholder
- **content top** — top of the title placeholder
- **content left of body** — where the body slot starts, which is often not the title's left edge
- **right margin** — right edge of the body slot
- **content bottom** — where the footer band begins
- **gutter** — horizontal gap between repeated columns

Place on the grid. A block that is 0.05" off its neighbour is invisible in the editor and obvious on a projector. When a slide has several elements, they should share edges: same left edge, same column widths, same gap.

One alignment per axis. Mixed centring and left alignment on the same slide reads as unfinished, even when each element is individually tidy.

## 2. The vertical stack

Slide types share one stack, in this order:

```
kicker        (optional — flags an exception)
title         (short — names the subject)
sub-head/lead (optional, one line — carries the claim)
context block (optional, full width — explains the claim)
body
footer band   (never entered by content)
```

The relationships matter more than the absolute values:

- The kicker sits **one line above the title**, sharing the title's left edge.
- The gap between title and body is **larger** than the body's own line spacing — otherwise the title reads as another body line.
- The title's y-position is **identical across slides of the same type**. Drifting titles between pages is the most common "why does this deck feel wrong" cause.
- Nothing enters the footer band; the master already occupies it.
- A sub-head shares the body's left edge and sits closer to its own body than to the title above it — proximity is what binds it to the right block.
- The **claim lives in the sub-head**, one line, at the sub-head's size. The title names the subject; the sub-head says what about it.
- When the claim needs more than one line to land, add a **context block**: a full-width band between the sub-head and the content, spanning the content width, holding two or three lines of small body text. It buys explanation without inflating the title or the sub-head, and it is cheaper than a second slide when the point is a nuance rather than a new idea.

## 3. Kickers (eyebrows)

A kicker **flags an exception**. It is the strip that tells a reader, before they read the slide, that something about this page is different: a risk, a decision that is needed, a status change, a caveat, a restricted source, an open item. It is not navigation, not a subtitle and not a callout box.

- **Use it only when the slide carries a message the reader must not miss** — and not otherwise. Because it marks the exceptional, it is rare: most slides have none. If every slide in a section carries one, none of them is exceptional and the device stops doing anything.
- **Not a section label.** Repeating the same strip on every page to say where you are ("FINANCIALS", "PHASE 2") is navigation. Navigation belongs to section dividers, the deck's structure and — when a deck needs continuous wayfinding — a dedicated progression bar (section 12), not to the one slot whose job is to grab attention.
- **Not a repeat.** If the kicker says what the title or sub-head already says, delete it. The same point stated twice, one above the other, is the commonest way a slide gains a redundant line.
- **Not a callout.** A callout is a body element — a box or a block carrying supporting detail. The kicker is a short flag; the supporting detail goes in the context block (section 2) or the body.
- **Form:** 2–5 words, no terminal punctuation, no colon. Uppercase where the template's slot is styled that way, sentence case otherwise — follow the slot rather than inventing a style.
- **Size:** roughly 40–50% of the title size, with light letterspacing. If the template ships a dedicated kicker slot, use its size and never scale the text to fit — shorten the words.
- **Colour:** one theme colour, usually the accent, used the same way every time so the flag is recognisable at a glance. It should read as a marker, not as a second headline.
- **Count:** at most one per slide, and none on covers, section dividers, quote pages or closing slides — the title or the image carries those.
- **Placement:** same left edge as the title, same y on every slide that carries one, in a placeholder rather than a loose text box so it inherits the template's size and colour.

## 4. Titles

- Titles are **short and factual**: two to six words, a noun phrase that names the subject. Sentence case, no terminal full stop, one line where possible and never more than two.
- Do not put the argument in the title. A long title is the most common way a page starts to feel crowded — it grows the headline, pushes the body down and competes with the content it is meant to introduce.
- The **claim belongs in the sub-head**, one line under the title. When the claim needs more than a line, add a **full-width context block** before the content (section 2). That gives three levels of explanation — subject, claim, context — each at its own size, instead of one overloaded headline doing all three jobs badly.
- Take the size from the template. If a title does not fit at that size, the title is too long; rewrite it shorter, never reduce the size, and never let a title push the body down.
- On a multi-column slide, titles share a baseline and stay short enough to sit on one line each; unequal baselines or unequal line counts make equal columns look unequal.

## 5. Body text

- 45–75 characters per line; roughly 3–5 lines per text block. Wider than that and the eye loses the line.
- Around six bullets maximum. Beyond that, split the slide or cut content — a slide is not a document page.
- Hierarchy by **size and weight**, not by colour. Coloured body text fights the accent colour used for emphasis.
- Left-align, ragged right. Do not justify and do not centre running text.
- Space between paragraphs greater than space between lines, so grouping is visible without boxes.
- Sub-heads sit directly above their paragraph, with a gap below them smaller than the gap to the previous block.
- **Write full sentences.** Body and card copy should be presentation-ready prose a presenter can speak from, not telegraphic fragments. No brevity directive applies by default: the only standing constraints are the template's geometry and type sizes and the short-title rule (§4). If those force text to be cut, call the constraint out explicitly instead of silently thinning the copy.
- **Commands as command-line boxes.** Where a slide shows an install or update command, present it in a black box with white *proportional* theme type (white on black, never monospace). Show only the user-facing command itself — no script names, no flags, no arguments; the prose around it explains what happens when it is run.
- **Keep any content record in sync.** Where a deck has a slide-by-slide content record (Markdown copy of the deck), update it paragraph-for-paragraph in the same change as the builder; a record that lags the deck resurrects deleted wording.

## 6. Icons

Icons buy **recognition speed**, not decoration. Place them so the eye lands on the label, not on the artwork.

**Size.** Work in three bands and stay in one of them per slide:

| Use | Size | Notes |
|---|---|---|
| Inline with text / small card | 0.25–0.45 in | the common case |
| Diagram node, card header | 0.4–0.7 in | one per card, same size |
| Feature card (icon left, § below) | 0.65–0.9 in | 1–3 cards per slide only |
| Hero / single statement | 0.8–1.2 in | one per slide at most |

Every icon in a row or grid is **exactly the same size**, even when their artwork has different ink coverage.

**Alignment.**

- Inline with text: align the icon's optical centre to the **cap height of the first line**, not to the text box's bounding box. Descenders and line spacing make box alignment look low.
- In a card: equal inset from the card's left and top edges, and the same inset in every card.
- Icon and label sit on a shared baseline or optical centre — pick one and repeat it.
- Keep the artwork's own padding; never crop to the ink to make icons look bigger.

**Circled icons.** Where a card or statement carries an icon, put the icon inside a circle — it reads as a deliberate mark rather than a stray picture, and the ring gives the glyph breathing room. Draw the circle first and centre the icon on it, keeping the icon's own padding: the circle is a margin around the glyph, not a crop to its ink. Two treatments, pick one per deck and use it everywhere:

- **Filled circle** — fill a theme colour that differs from the card/surface (a neutral tint one step lighter, or a muted accent), with a thin outline in the card-edge family. The icon variant must contrast the *circle's* fill, not the card behind it — check the pairing against the fill. On a coloured or gradient card, test the pairing rather than assuming: thin coloured outline glyphs (cyan/blue strokes) wash out on a light (near-white) circle and read far better on a **black fill with a white ring**, where the ring separates the disc from the dark card and the glyph pops on black; reserve a light circle for dark or solid glyphs. A dark circle on a dark gradient needs that light ring — without it the disc's edge disappears into the card.
- **Outline-only circle** — no fill; the ring is used purely as a margin. 1–1.5 pt line in a theme or accent colour. The icon variant is chosen for the surface, as usual.

Diameter ≈ 1.4–1.6× the icon size (about 0.08–0.15 in of air on each side for standard icons). Identical diameter, fill and line for every icon in a row, and across a deck. Never circle one icon in a row and leave the rest bare, and never mix filled and outline circles on one slide. In a card, the padding inset is measured to the *circle's* edge, the same on all four sides of every card.

**Card patterns.** Two patterns cover most card slides; pick one per slide.

- **Standard card** — small circled icon at the top-left, heading beside it, body below at full card width. For grids of three or more cards and for dense slides (four to seven items) where every card must carry comparable text. Icon 0.25–0.45 in, circle ≈1.5×, heading in the card-heading size, body at body size or one step below.
- **Alternate / feature card** — a larger icon on the left inside a larger circle, with the title and content padded to the right of the icon column for more impact. Use it where applicable: one to three cards per slide, a key statement or takeaway, an explainer or how-to panel, an agents/services pair, a workflow step that carries the slide. Icon 0.65–0.9 in, circle 1.0–1.35 in (≈1.5× the icon), circle vertically centred in the card. Text starts after the icon column plus ≈0.3 in of gap; padding is generous on all sides (0.3–0.35 in top, right and bottom — more than a standard card). Heading one size step above the standard card heading; body at body size. Measure the card's height from the wrapped text at the *reduced* text width — never reuse a standard card height, the narrower column wraps more lines. Not for dense grids: squeezed into a four-across row, the text column becomes too narrow to read.

One pattern per slide; alternating patterns across slides is rhythm, mixing them within a grid is noise.

**Card backgrounds.** A card may carry a solid theme colour or a darkened theme gradient instead of a flat neutral — the template's bright gradient darkened until white/light body text stays legible on every stop. Keep the stops dark, keep one background per deck (or per slide type), and give the circle its own contrast against it (see Circled icons — thin coloured glyphs on a dark gradient need a black fill with a light ring to read as marks rather than watermarks).

**Colour.** Use the variant made for the surface: light artwork on dark, dark artwork on light. Where the library offers a coloured/gradient variant of a glyph, **prefer it** — coloured glyphs read as designed marks and carry the deck's accent identity; white/black variants are the surface-matched fallbacks for glyphs (and whole categories) that exist only in monochrome. Do not recolour a single icon to "match" — a deck with one hand-tinted icon looks broken. Never place a mid-tone icon on a mid-tone background, and never place a thin coloured outline glyph on a dark circle of similar value (see Circled icons).

**Thickening thin glyphs.** Library glyphs are often thin outlines that go faint at card sizes, and enlarging the icon is not always an option. Where the SVG is available, thicken the vector: these glyphs are usually filled paths with no stroke, so adding a stroke in the path's own fill (same colour or gradient, `stroke-linejoin="round"`) widens every filled region by half the stroke width. Add roughly 1.5–2 units on an 80-unit viewBox (≈ doubling the line); more closes counters and merges fine detail — check the densest glyph in the set before committing. Embed the SVG in the deck as the picture's `svgBlip` with a PNG fallback, and dilate the fallback PNG by the equivalent amount so viewers that ignore SVGs show the same weight. python-pptx cannot insert SVG directly: insert the PNG, then post-process the saved package (add the SVG part, a slide relationship and the `svgBlip` extension).

**Family.** One drawing family per deck: same stroke weight, same level of detail, same corner treatment. Mixing outline and filled icons, or flat and 3-D, is the fastest way to look assembled rather than designed.

**Meaning.** One icon, one concept, used once. Reusing a glyph for two different ideas in one deck teaches the reader to ignore it.

**Spacing.** Gap between icon and its label stays constant (roughly the width of the icon's padding, typically 0.08–0.15 in). Icons in a row are separated by the column gutter, not by ad-hoc spacing.

## 7. Imagery

- Preserve aspect ratio: **crop, never stretch**. A stretched face is worse than no photo.
- Full-bleed only where the layout was designed for it; otherwise keep inside the content area.
- Never cover the subject — face, hands, product — with text or a logo.
- Text over a photograph needs a scrim: a gradient or translucent panel behind the type, or the text moves to the calm area of the image.
- Keep one treatment across the deck (same tint, same blur, same crop logic). Mixed treatments look like borrowed images.
- Photographs are not background texture for body copy. If the text needs to survive, the image must recede.
- **Covers and titles:** where a template offers both bright artwork and dark coloured artwork (near-black pages with a soft blue/violet/teal glow, kept as layout backgrounds or media), prefer the **dark coloured artwork with light/white type** for the cover/title slide. Bright artwork (e.g. a cyan wash) forces dark type and reads as a different, lighter deck; reserve it for the layouts designed around it (quotes, people pages) rather than the title. Derive the type colour from the actual artwork, never from the theme in the abstract.

## 8. Charts

- One message per chart. Put the claim in the chart's own title or in the slide's sub-head; keep the slide title to the subject (section 4).
- Use the theme palette; colour the point you are making and leave the rest neutral. A chart with six accent colours has no point.
- Label directly on the series where possible; a legend forces a second lookup.
- No 3-D, no shadows, no chart borders, minimal gridlines. Axis text must stay legible at projection size — if it has to shrink below the body scale, the chart has too much data.
- Consistent number formatting and units across every chart in the deck (same decimals, same currency, same date format).

## 9. Colour and contrast

- Type colour is determined by the **surface**, not by the deck's theme in the abstract. Check the actual background of the layout you are on before choosing white or black.
- Accent colour for roughly a tenth of the page: the thing you want seen. Everything else is neutral.
- Do not introduce colours outside the theme. Extended chart palettes are for charts only; using them as brand accents breaks the system.
- Keep contrast high enough for a projector in a lit room. Mid-grey body text on a mid-tone background looks elegant on a laptop and vanishes on a wall.
- Colour carries meaning consistently: if accent means "recommended", it must never also mean "warning".

## 10. Density and rhythm

- One idea per slide. If a slide needs a paragraph of explanation, it is two slides.
- Vary slide type every few pages: text, image, statement, data. A run of identical text slides reads as a document.
- Whitespace is a design element. Filling to the margins makes every page feel equally important, which means none is.
- If content does not fit, cut or split. Reducing type below the template's body size is never the answer — it is the one change a reader can always feel.

## 11. Furniture

- Footer text, logo and slide number come from the master. Never retype the footer or place your own logo; duplicates drift to slightly different positions.
- Page numbers on every content slide; none on the cover and section dividers.
- Avoid dates and version strings that go stale between drafts unless the deck is a dated deliverable and someone owns updating them.

## 12. Section progression bars (optional)

A progression bar is a horizontal strip that names every section of the deck and marks the one you are in. It is optional, and it is navigation rather than decoration: it earns its place only when the audience needs to know where they are inside a long, structured argument. Adopt it deliberately for the whole deck or not at all — a bar on some pages and not others reads as a mistake.

**Chevrons or plain segments.** A chevron bar — arrow-shaped blocks butted together, each pointing into the next — implies **sequence**, so use it only where the sections genuinely run in order. For parallel or unordered sections (workstreams, options, regions, pillars) use plain segments with no arrow point; chevrons would promise a sequence that does not exist.

**Six sections maximum.** This is a ceiling, not a preference. Every chevron has to hold a readable label, and beyond about six the labels either drop below the body scale or truncate to fragments. If the deck has more sections, do not compress the bar: drop it and rely on dividers, or group the sections into fewer, broader ones before designing anything.

**Placement is outside the content.** The bar lives in the header band above the title or in the footer band below the body, whichever the design leaves free. It must not push the content top down, narrow the body column or enter the safe area. If neither band has room at full content width, the deck cannot carry a bar — remove it rather than shrink the content to make space.

**The active section is the only thing that stands out.** The current section takes the accent fill; every other chevron stays quiet — outline, mid-grey or a tint. Do not also colour past and future differently unless the deck is measuring progress rather than location; two competing colour codes inside a 0.3" strip read as noise.

**Short section titles are a precondition.** Chevron labels run to one or two words, roughly 12–15 characters; anything longer wraps, truncates or forces the label size down. Deciding to use the bar therefore constrains the section names, which is why the decision comes before the agenda is written. The wording must then be identical on the bar, the agenda page and that section's divider — three phrasings of the same section is the commonest way the device falls apart.

**It arrives with an agenda and dividers you have to design.** Generic templates rarely ship a chevron bar, so adopting one means building the matching pages: an agenda that lays the same six sections out at a readable size and sets the pattern, and separator pages using the same shapes and names with the section being entered marked. Budget that work or skip the bar — a bar whose agenda and dividers do not match it looks bolted on.

**Where it appears.** Every slide that is not a cover, agenda, section divider, quote or closing page carries it. This is the one legitimate exception to "navigation is not repeated": a single strip in the furniture band can repeat without stealing attention from the slide, because it never enters the content area.

**Geometry.** Chevrons butt together with no gap — the point is what connects them — overlap the notch by a consistent amount, and are **equal width**; sizing each to its label makes the strip look accidental. Centre each label in its chevron, hold one text size across all of them, and align the strip to the content's left and right edges so it reads as part of the grid rather than a floating row of badges.

**Failure modes to check for.** More than six sections; labels ending in an ellipsis; the bar squeezed into the title area; two sections highlighted at once; wording drifting between bar, agenda and dividers; chevrons on sections that run in parallel.

## 13. Spacing metrics

- Build on a rhythm: multiples of 0.1 in or 8 pt, rather than eyeballed values like 0.13.
- Equal **gaps** between repeated blocks, not equal edges. Three cards sized to the space between them look even; three edge-aligned cards with a ragged right edge do not.
- Same gutter horizontally and vertically where a grid repeats.
- When in doubt, align to the element above and match the gap used on the nearest similar slide.

## 14. Deriving defaults from a template

When the template gives no explicit rule, derive one from what it does provide:

1. Measure the title size and the body size. The ratio between them sets the "how loud is a title" character of the deck.
2. Measure the kicker (if any) and express it as a fraction of the title size — that fraction is the template's own convention.
3. Measure the gap from title baseline to first body line, and express it as a multiple of body line spacing.
4. Measure the icon used in the demo slides and take its band (inline / card / hero) as the template's icon scale. Note whether the demo circles its icons, and if so which treatment (filled or outline-only) and the circle-to-icon ratio — that becomes the deck's circle convention (§6). Check which colour buckets the icon library actually contains per category: some categories are monochrome-only, so record that before promising coloured glyphs in the descriptor.
5. Measure the margin and express content width as a fraction of page width; use that fraction when you need a column inside the content area.
6. Record all of it in the descriptor, so nobody has to repeat the measurement.

If the template contradicts a rule in this document (a kicker smaller than body text, a title that moves between layouts, icons at three sizes in one row), the template wins for output — but say so in the descriptor, because the next author will otherwise assume it was a mistake.

## 15. Pre-flight checklist

Before the deck leaves the building:

1. Every element sits on the measured grid; nothing is 0.05" adrift.
2. Titles are short noun phrases, at the same y on every slide of the same type; the claim sits in the sub-head, and longer context in a full-width block above the content.
3. Kickers are rare and flag an exception: never a repeated section label, never a restatement of the title, never a callout; none on covers/dividers.
4. Any progression bar names every section, sits in the header or footer band rather than the content, covers six sections at most, and marks exactly one as current.
5. Icons are one family, one size per row, correct variant for the surface — coloured/gradient where the library offers it, white/black only as surface fallbacks (and, if circled, contrasting the circle fill), aligned to cap height or card inset; circles are one treatment deck-wide, and feature-card text clears the icon column.
6. Every text block is inside the content area; nothing enters the footer band. Copy is presentation-ready full sentences (no telegraphic fragments), and any content-record document matches the deck paragraph-for-paragraph.
7. No type below the template's body size; nothing shrunk to fit.
8. Images cropped, not stretched; no subject covered by text. Cover/title uses the preferred (dark coloured, where offered) artwork with type colour derived from it.
9. Charts: message in the chart title or sub-head, theme palette, legible labels, consistent formatting.
10. Contrast checked on the real background, not on the theme's default.
11. Footer, logo and slide number come from the master; no manual duplicates.
12. No placeholder or demo text anywhere (`Lorem`, `SECTION TITLE`, `Click to edit`).
13. Fonts and colours come from the theme — no hard-coded overrides.
