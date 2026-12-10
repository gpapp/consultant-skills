# consultant-skills

OpenCode skills and agents for document-based consulting work. This repository holds plain files, not an OpenCode plugin.

## Layout

- `skills/<id>/SKILL.md` — one folder per skill, with its supporting files beside it.
- `agents/<id>.md` — one OpenCode V2 agent definition per file.

Copy the item itself into the corresponding OpenCode directory; do not copy the `skills/` or `agents/` wrapper.

## Skills

- **processing-raw-intake** — Use when converting raw source documents (PDF, DOCX, PPTX, XLSX) in a raw intake folder into Markdown in processed intake, especially when every detail must survive but page numbers, running headers/footers and decorative graphics must not. One Markdown per source, mirrored basename and topic, verified for completeness.
- **setup-document-repo** — Use when setting up a new document-only repository for source documents that needs raw intake, processed Markdown copies, templates, working materials and published outputs. Creates the folder tree plus the root governance files and a per-topic pair (`WORKING_INSTRUCTIONS.md` for topic conventions, `WORKING_MEMORY.md` for what the topic has established with its sources); never invents company facts to fill them. Topic folders carry a two-digit creation-order prefix and are created only in the lifecycle stages that need them, so the tree does not fill with empty folders.
- **pptx-builder** — Use when turning a Markdown description into a PowerPoint deck from a .potx/.pptx template in 10 Templates/, recreating an existing deck, or using template-driven slides, card grids, kickers, chevrons, or WIP deck builds. Markdown is the source of truth; the compiler renders onto a selected template. Icons are named by concept and resolved to the template's own line-art PNGs, an MIT-licensed Fluent SVG set (portable and recolourable), or a Segoe glyph chip — one mechanism and one glyph family per deck, enforced by `--check`.
- **pptx-template-processing** — Use when turning a demo deck into a reusable template pack: strip the slides into a clean `.potx` plus an editable `.pptx` twin, write the layout/usage descriptor, and extract icon and brand assets into a browsable SVG+PNG library. Facts come from the deck's own XML, so nothing is template-specific. Pairs with `pptx-builder`, which consumes the pack: this skill builds the template, that one builds decks onto it.
- **multi-threading-enterprise-deals** — Use when a technology opportunity involves a buying committee of four to six roles (for example CIO, CISO, CFO, business sponsor, procurement and IT operations) and you need to map influence and access, sequence outreach and tailor the value proposition per role over a long cycle.
- **twelve-vector-account-expansion** — Use after a successful engagement to map horizontal, vertical, organisational, initiative and referral expansion paths and set a regular touchpoint cadence, so adjacent mandates and new economic buyers are captured systematically.
- **linkedin-authority-system** — Use when building long-term inbound credibility as a technology advisor through a consistent posting cadence, a keyword-optimised profile and a mix of story, framework and opinion that makes frameworks on cloud, data, AI and governance findable and trusted.
- **winning-proposal-architecture** — Use when structuring an IT strategy proposal or statement of work; it orders situation, objectives, methodology, roles, fee tiers and terms. The tiered-fee sections reflect a solo practice and need adapting to enterprise procurement.
- **retainer-architecture** — Use when converting a one-off advisory engagement into outcome-anchored recurring monthly work, such as a fractional or virtual CIO relationship. Team-level and enterprise-procurement contexts need adapting.
- **conceptual-agreement** — Use before writing any proposal: the alignment ritual that confirms objectives, measures of success, budget and decision authority with the economic buyer up front. Written from a solo-consultant perspective; larger firms add governance gates.
- **industry-objection-playbook** — Use when a prospect says "you don't know our industry"; it reframes outsider pattern recognition and offers a low-risk pilot. Sales/prospect framing — useful in new-client conversations, not delivery.

## Third-party skills

The seven skills above are imported from [peterod99/consultant-skills](https://github.com/peterod99/consultant-skills), a library of 20 B2B consulting playbooks distilled from 170+ courses. They are licensed under the MIT License (`Copyright (c) 2026 Peter O'Donnell`); the copyright and permission notice is retained as `LICENSE` in each skill folder. Original source files:

- [multi-threading-enterprise-deals](https://github.com/peterod99/consultant-skills/blob/main/multi-threading-enterprise-deals/SKILL.md)
- [twelve-vector-account-expansion](https://github.com/peterod99/consultant-skills/blob/main/twelve-vector-account-expansion/SKILL.md)
- [linkedin-authority-system](https://github.com/peterod99/consultant-skills/blob/main/linkedin-authority-system/SKILL.md)
- [winning-proposal-architecture](https://github.com/peterod99/consultant-skills/blob/main/winning-proposal-architecture/SKILL.md)
- [retainer-architecture](https://github.com/peterod99/consultant-skills/blob/main/retainer-architecture/SKILL.md)
- [conceptual-agreement](https://github.com/peterod99/consultant-skills/blob/main/conceptual-agreement/SKILL.md)
- [industry-objection-playbook](https://github.com/peterod99/consultant-skills/blob/main/industry-objection-playbook/SKILL.md)

Each imported skill keeps its original five-section structure (When to use, The framework, How to apply it, Common traps, Source credits) with a gpapp reference line added below the heading.

## Agents

- **ai-mode** — An OpenCode V2 subagent for Google-like grounded web research. It expands the question into targeted queries, gathers and dedupes candidate URLs, fetches primary sources first, ranks them for relevance, authority and freshness, checks gaps with at most one follow-up round, and returns an answer box, a compact ranked source table and inline citations so raw search results never clutter the parent context. It keeps a scratch source register and rolling summary under `.ai-mode/` in the project and deletes them before returning. The definition lives in `agents/ai-mode.md`.

- **processing-raw-intake** — An OpenCode V2 subagent that converts raw source documents (PDF, DOCX, PPTX, XLSX) into complete Markdown under `01 Processed intake/`, mirroring the source basename and topic folder. It transcribes every substantive fact, figure, table cell and clause, drops page numbers, running headers/footers and decorative graphics, verifies coverage, and updates the processed intake index. Heavy extraction output stays in the subagent's context; the parent receives only a compact completion report. The definition lives in `agents/processing-raw-intake.md`.
Copy `agents/ai-mode.md` to `~/.config/opencode/agents/ai-mode.md` (all projects) or `<project>/.opencode/agents/ai-mode.md` (one project). Then invoke `@ai-mode` in a prompt, or let the primary agent select it from its description. The definition uses V2 frontmatter: `mode: subagent` and an ordered `permissions` list; it deliberately does **not** use the deprecated V1 fields `tools`, `permission` or `temperature`.

### ai-mode scratch memory

The agent writes only inside `.ai-mode/<run-id>/` in the project it runs in: `sources.md` (the source register — one row per source with URL, date fetched, authority, status and a one-line claim) and `summary.md` (a rolling summary, rewritten per research block, every bullet carrying the `[S#]` ids it rests on). It stores references, never page bodies, so raw text can leave the context without losing the trail. Its first write is `.ai-mode/.gitignore` containing `*`, so an interrupted run cannot be committed; adding `.ai-mode/` to the project `.gitignore` is a sensible second line of defence. The run directory is deleted before the agent answers.

Permissions stay locked down: everything is denied except `websearch`, `webfetch`, reading and editing `.ai-mode/*`, and the two shell commands needed for cleanup (`rm -rf .ai-mode/*`, `rmdir .ai-mode`). V2 has no delete tool, which is why cleanup is a narrow shell allow rather than a general one.

### ai-mode and context compression

When a research block closes, the agent folds its findings into `summary.md` and calls the DCP `compress` tool on that block so the raw search results and pages leave its context. DCP does not expose `compress` to subagents by default; enable it in `~/.config/opencode/dcp.jsonc`:

```jsonc
{
  "$schema": "https://raw.githubusercontent.com/Opencode-DCP/opencode-dynamic-context-pruning/master/dcp.schema.json",
  "experimental": {
    "allowSubAgents": true
  }
}
```

The two scratch files are the primary memory, so the agent works without this setting — the rolling summary is what it answers from either way, and `compress` only reclaims context sooner. Keep `compress.permission` at its default `allow`; setting it to `deny` removes the tool entirely.

## Install

One installer covers Windows, macOS and Linux, and both harnesses.

| Harness | Skills | Agents |
|---|---|---|
| OpenCode | `~/.config/opencode/skills/<id>/` | `~/.config/opencode/agents/<id>.md` |
| Claude Code | `~/.claude/skills/<id>/` | `~/.claude/agents/<id>.md` |

Requires Python 3.8 or later; the installer uses only the standard library and needs no virtual environment.

```sh
git clone https://github.com/gpapp/consultant-skills.git
cd consultant-skills
./install.sh                    # macOS / Linux: both harnesses
```

```powershell
git clone https://github.com/gpapp/consultant-skills.git
cd consultant-skills
.\install.ps1                   # Windows: both harnesses
```

Or call the installer directly on any operating system:

```sh
python3 install.py --harness opencode     # one harness
python3 install.py --harness claude
python3 install.py --pull                 # update the checkout first
python3 install.py --dry-run              # show what would change
```

The installer replaces only the skill folders and agent files whose names this pack owns; skills from other sources are left alone. Subagent front matter is converted per harness: OpenCode agents keep `mode` and the ordered V2 `permissions` list, while Claude Code agents receive `name` and a `tools` list restricted to `WebSearch` and `WebFetch`. Claude Code has no path-scoped write permission, so `ai-mode` runs read-only there and keeps its register in context instead of on disk — see its `Scratch` line.

### Platform requirements

| Requirement | Needed for | Notes |
|---|---|---|
| Python 3.8+ | installer, and all deck builds | the installer uses only the standard library |
| LibreOffice (`soffice`) | `--render` only | on macOS the app path is detected automatically |
| Poppler (`pdftoppm`) | `--render` only | Converts the PDF to PNGs |
| Segoe Fluent Icons / MDL2 | glyph icons only | Windows only; use SVG icons on other platforms |
| python-pptx, lxml, Pillow, PyYAML | pptx-builder and pptx-template-processing scripts | `pip install python-pptx lxml Pillow PyYAML` |
| pypdf, pdfplumber, python-pptx, openpyxl, lxml | processing-raw-intake (via the Anthropic document skills) | install in the Python env used for document work |

`install.py` checks and reports the platform tools at the end of every run. `--check` and `--build` need only Python and the template; rendering adds LibreOffice and Poppler. The Python packages above are not checked by the installer — install them in the environment used for document work.

## Update

Pull the checkout and reinstall. The installer refreshes both skills and agents, so a pack update also replaces `ai-mode`:

```sh
git -C consultant-skills pull --ff-only
python3 install.py --pull          # or: ./install.sh --pull
```

`--pull` fetches first, then installs; `--dry-run` shows what would change without touching anything. Run it from the checkout, or point `git -C` at wherever you cloned it.

Restart OpenCode afterwards so it re-reads the agent definitions. If you enabled `experimental.allowSubAgents` for `ai-mode`, restart the background service too:

```sh
opencode service restart
```

## Deployment in OpenCode

OpenCode discovers skills from a `SKILL.md` with valid YAML frontmatter (`name`, `description`). The `description` is the trigger text: it says only *when* to use the skill, beginning with `Use when...`; the native `skill` tool lists and loads skills by their bare id.

Install these skills in either of two ways:

- **Project skills** (recommended, shared with a workspace): copy or symlink each `skills/<skill-id>/` folder into `<project>/.opencode/skills/<skill-id>/`. OpenCode V2 gives project skills priority over personal and Superpowers skills.
- **Personal skills** (available across your projects): copy each `skills/<skill-id>/` folder into `~/.config/opencode/skills/<skill-id>/`.

No plugin config or `index.js` is needed for this repository. Restart OpenCode after adding a skill so it is discovered, then check with `use skill tool to list skills`.

Tool names in the skill text follow the OpenCode V2 mapping: `read`, `write`/`edit`/`patch`, `shell`, `grep`/`glob`, `webfetch`/`websearch`, and `subagent` (with `agent: "general"`, or `"explore"` for codebase exploration). V2 has no todo tool, so plans are tracked in a markdown file.

## Skills referenced elsewhere

Neither of the two sets below is bundled here. They are installed separately, and this repository's skills are written assuming they are present.

### Superpowers

These skills were developed and checked with the original Superpowers skills `brainstorming`, `writing-skills`, `test-driven-development`, `verification-before-completion` and `dispatching-parallel-agents`. Those originals are **not included in this repository** and must be installed separately for your OpenCode harness. On OpenCode V2 (2.0.4 or later), add to `opencode.json`:

```json
{
  "plugins": ["superpowers@git+https://github.com/obra/superpowers.git"]
}
```

Restart OpenCode after installing. Verify with `Tell me about your superpowers`. See the [Superpowers OpenCode install guide](https://github.com/obra/superpowers#opencode) and [full OpenCode docs](https://github.com/obra/superpowers/blob/main/docs/README.opencode.md).

### Anthropic document skills

`processing-raw-intake` reads PDF, DOCX, PPTX and XLSX sources, and a document repo writes Word, slide and workbook deliverables. Both jobs are done properly by the document skills published in [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills): **`docx`**, **`pdf`**, **`pptx`**, **`xlsx`**.

They are referenced rather than vendored here for two reasons: they are Anthropic-licensed (each folder carries its own `LICENSE.txt` and `THIRD_PARTY_NOTICES.md` applies), and upstream keeps the parsers current — `pdfplumber`, `python-docx`, `python-pptx`, `openpyxl` — which is what makes intake extraction deterministic instead of guessed at.

Clone once and copy the four folders next to this repository's skills (personal install shown; use `<project>/.opencode/skills/` for a project install):

```sh
git clone https://github.com/anthropics/skills.git
cp -r skills/skills/docx skills/skills/pdf skills/skills/pptx skills/skills/xlsx ~/.config/opencode/skills/
```

On Windows:

```powershell
git clone https://github.com/anthropics/skills.git
Copy-Item .\skills\skills\docx,.\skills\skills\pdf,.\skills\skills\pptx,.\skills\skills\xlsx -Destination "$env:USERPROFILE\.config\opencode\skills" -Recurse
```

Four more skills in that repository earn their place once the output matters rather than the intake: `theme-factory` and `brand-guidelines` when deliverables must carry a house style, `canvas-design` for visual artifacts, `internal-comms` for announcements and status writing. They are optional; the four document skills are not.

Keep the ids exactly as published. `docx`, `pdf`, `pptx` and `xlsx` are distinct from the ids in this repository, so both sets load side by side.

Skill ids here are distinct from Superpowers ids, so project skills take precedence without a name collision. `setup-document-repo` also refers to `processing-raw-intake`; that skill **is** bundled in this repository, so no separate installation is needed for it.

## License

The repository's own content is [MIT licensed](LICENSE), copyright (c) 2026 Gergely Papp.

The seven imported playbooks listed under [Third-party skills](#third-party-skills) are MIT licensed by Peter O'Donnell; each of their skill folders keeps the original copyright and permission notice in its own `LICENSE` file. The Superpowers and Anthropic skills referenced above are not vendored here and keep their own upstream licenses.
