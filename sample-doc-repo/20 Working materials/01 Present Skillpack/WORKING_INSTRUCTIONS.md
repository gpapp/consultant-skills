# 01 Consultant Skills Pack

Topic conventions for the explainer deck that presents the consulting skills pack.

## Scope

- Deliverable: `Using-the-Consulting-Pack.pptx` — an explainer for consultants who are about to use the pack: what it is, how to install and update it, what the eleven skills and two agents do, how they chain, and the conventions that keep it usable.
- Audience: consultants, assumed to be technically comfortable but new to this pack.
- Language: English.

## Sources

- Pack facts come from the consultant-skills repository root (canonical copy; `README.md`, `skills/*/SKILL.md`, `agents/*.md`). Quote the repo, not a local install.
- Template: `10 Templates/00 Document Skillpack/Document-Skillpack.potx` (slide-free template pack from this repo).
- Template rules: `10 Templates/00 Document Skillpack/Document-Skillpack-template-guidance.md`, plus the general composition rules in `skills/pptx-template-processing/references/pptx-layout-conventions.md`.

## Build

- `build_deck.py` in this folder generates the deck with python-pptx against the slide-free template. Re-run it rather than hand-editing the deck.
- Layout numbers are slideLayout file indices (01–71), as documented in the guidance.
- QA: export slide PNGs through PowerPoint 16 COM (`Slides(i).Export(...)`) into `renders/` and inspect them. LibreOffice is not installed on this machine.

## Rules

- No placeholder text may survive; delete every unused placeholder instead of leaving prompts.
- Keep titles short; put the claim in the sub-head and longer context in the body.
- Never edit files in `10 Templates/`; copy what is needed.

