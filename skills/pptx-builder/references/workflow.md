# Command and verification workflow

## Commands

Run the wrapper from anywhere; it sets the project Python environment and changes
into the tool folder before invoking the compiler.

```powershell
& ".\03 WIP\Deck Builder\build.ps1" --source deck.md --check
& ".\03 WIP\Deck Builder\build.ps1" --source deck.md --build
& ".\03 WIP\Deck Builder\build.ps1" --source deck.md --patch
& ".\03 WIP\Deck Builder\build.ps1" --source deck.md --render
```

| Flag | Effect |
|---|---|
| `--check` | Parse, validate and report. No files written. |
| `--build` | Regenerate the whole deck from the template; write `.pptx` and `.sync.json`. |
| `--patch` | Sync Markdown into an existing generated deck, touching only changed slides. |
| `--render` | Build, convert to PDF (LibreOffice), export PNGs (Poppler), write a contact sheet. |
| `--source` | Markdown file; defaults to `deck.md` in the tool folder. |
| `--output` | Override the front-matter output path. |
| `--template` | Override the front-matter template path. |
| `--dpi` | PNG resolution for `--render` (default 150). |

`--render` requires LibreOffice at `C:\Program Files\LibreOffice\program\soffice.exe`
and `pdftoppm` on PATH. Both are available in this environment.

Front-matter `template:` and `output:` paths are resolved relative to the
Markdown source file. Rendered output goes to
`output/render/<deck stem>/contact-sheet.png` and `slide-N.png`.

## Choosing build or patch

**Use `--build`** for normal work. A full rebuild takes seconds and guarantees
the `.pptx` matches the Markdown exactly. This is the safe recovery path.

**Use `--patch`** only when the generated `.pptx` has manual PowerPoint edits
that must survive. It reads the sidecar manifest and fingerprints each slide:

- Legacy slides are fingerprinted over `layout:` plus their YAML.
- Declarative slides are fingerprinted over `base:` plus their YAML.
- Slide number and section are excluded, so reordering and renaming sections
  do not force a redraw.

Unchanged slides are reused untouched, so their manual edits survive. Changed
slides are rebuilt fresh on the master and swapped in. Added, removed and
reordered slides are matched by fingerprint; footers are renumbered. Deck-level
metadata changes are applied without redrawing slides.

`--patch` refuses if the sidecar is missing or the template SHA-256 differs from
what was recorded. Run `--build` to recover in either case. `MANIFEST_VERSION`
stays at 1 — legacy manifests remain valid after the declarative upgrades.

## Verification checklist

1. Run `--check`. Fix hard errors; note soft warnings.
2. Run `--render` when geometry or long copy changed.
3. Open the contact sheet, then inspect any suspicious slide at full size.
4. Check: text inside card edges; title wrapped into subtitle; panels with large
   empty bands; kicker/footnote collisions; table rows overlapping; cover title
   inside the background.
5. If recreating a published deck, compare per-slide text coverage and list
   genuine gaps separately from shape-splitting false positives.

## Regression tests

From the tool folder:

```powershell
& "$env:USERPROFILE\.venvs\BRAIN_<client>\Scripts\python.exe" tests\test_sync.py
```

Four tests cover: manual edits surviving a no-op patch; a changed slide being
redrawn while unchanged manual edits survive; add/delete/reorder plus metadata
change; and refusal when the manifest is missing. All four pass.

## Known limitations

- Text fitting is estimated from character counts, not measured in PowerPoint.
  Long copy needs a visual render check.
- Patch mode does not copy per-slide image or hyperlink relationships. Safe today
  because the layouts use native shapes and the theme font only.
- The geometry is tuned for the supplied 16:9 template; a different master needs
  its own tokens.
- PowerPoint performs final font substitution. Keep the theme font token
  (`+mn-lt`); do not replace it with Arial.
