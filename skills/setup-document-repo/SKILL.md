---
name: setup-document-repo
description: Use when setting up a new document-only repository for source documents (PDF, Word, slides, spreadsheets) that needs raw intake, processed Markdown copies, templates, working materials and published outputs; creates the folder tree and the governance files that keep agents consistent.
---

# Setup Document Repository

> Consulting skills reference: [gpapp/consultant-skills](https://github.com/gpapp/consultant-skills).

## Overview

A document repository needs two things before any content arrives: a predictable place for every file, and written rules that tell a later agent where the truth lives. This skill sets up both by hand — folders first, then four root/topic files from the templates below. Core principle: **the structure and the rules are the deliverable**; do not invent company facts to fill the templates.

## When to use

- Starting a new repository that holds source documents and derived documents rather than code.
- Reorganising an existing document workspace that has drifted into ad-hoc folders.
- Onboarding a new topic into an already-structured repository (give it the next number, create only the folders it needs now, and add its working-file pair).

Do not use for a code repository, or for day-to-day work inside an existing document repository.

## Collect before writing

Ask only for what changes the output:

1. Target path (absolute or relative).
2. Topic names — one per major workstream, in the order they should be numbered.
3. Program/project identifier and contact email, if the domain has them. If not supplied, keep the `{{...}}` placeholder or set it to `TBD`; **never invent them**.
4. Python environment for document work, if known. Otherwise keep the placeholder.

Record any placeholder you leave in the final report so the owner can fill it in.

## Steps

1. **Create the seven lifecycle folders** at the target root, with these exact names:

   ```
   00 Raw intake/
   01 Processed intake/
   10 Templates/
   20 Working materials/
   30 Completed/
   90 Published raw/
   91 Published processed/
   ```

   Number every topic with a two-digit prefix in creation order — `00`, `01`, up to `99` — and carry that prefix wherever the topic appears, so the same topic sorts consistently at every stage. Assign numbers in the order the topics were supplied, give a new topic the next free number, and never renumber an existing topic: links and citations depend on the name staying put. Repositories that already exist keep their current names; apply numbering to new topics only.

   Create a topic subfolder **only in the lifecycle stage where it is needed now**, never the full cross-product in advance. `20 Working materials/<NN> <topic>/` is created for each topic because it holds the working-file pair; the other stages get their topic folder when the first file for that topic lands there — `00 Raw intake/<NN> <topic>/` when raw sources arrive, `01 Processed intake/<NN> <topic>/` when those sources are processed, and `10`, `30`, `90`, `91` on first use. An empty folder is a claim about work that does not exist yet. Deeper task folders created inside a topic follow the same `NN` creation-order prefix.

   Do not create `README.md` files in the lifecycle folders — the root `AGENTS.md` is the single onboarding guide.

2. **Write root `AGENTS.md`** from the template below. Keep every heading, in the given order, and keep the rules verbatim; replace only the `{{...}}` placeholders with collected values. Do not add a file map — `01 Processed intake/00_index.md` is the contents list.

3. **Write root `tasks.md`** from the template below. It is the single plan of record: `## Open`, `## In progress`, `## Done` — no other task lists anywhere.

4. **Write `01 Processed intake/00_index.md`** from the template below, with one section per topic.

5. **Write the topic's two working files** in `20 Working materials/<NN> <topic>/`, from the templates below: `WORKING_INSTRUCTIONS.md` for conventions specific to that topic, and `WORKING_MEMORY.md` for the research it has accumulated. Leave both thin at first — an honest stub beats invented content — and let them fill as the topic is worked.

6. **Verify before reporting done:**
   - all seven lifecycle folders exist;
   - topic numbers are unique, run from `00` in creation order, and are identical across every stage;
   - no empty topic folder exists — every topic folder that was created holds at least one file;
   - no stray `README.md` in the lifecycle folders;
   - `AGENTS.md` contains all headings: What this repo is, Folder layout, Parallel work, Workstream instructions, Plans and tasks, Read before you write, Conventions to preserve, Operational gotchas, Document tooling;
   - `tasks.md` contains exactly the three section headings;
   - the index references every topic and notes the one-source-one-file rule;
   - both `WORKING_INSTRUCTIONS.md` and `WORKING_MEMORY.md` exist in each `20 Working materials/<NN> <topic>/`;
   - no invented identifier, contact, tool path or company fact — unresolved values are visibly placeholders.

Report the created tree and any placeholders left for the owner.

---

## Templates

### `AGENTS.md`

```markdown
# AGENTS.md

## What this repo is

Document-only repository for **{{REPO_NAME}}** ({{ONE_LINE_PURPOSE}}). Raw source files, generated Markdown copies in processed intake, templates, and working deliverables; no code, manifests, tests, build/lint config, or CI. There are no build/test commands to run — changes are to documents, so inspect results by reading the rendered file. `AGENTS.md` and `.opencode/` stay at the root.

## Folder layout

Seven numbered lifecycle folders, organised by topic: {{TOPIC_LIST}} (not every folder has every topic yet). `00 Raw intake` = unprocessed inbox; `01 Processed intake` = cleaned source ready for use, indexed in `01 Processed intake/00_index.md`; `10 Templates`; `20 Working materials`; `30 Completed` = finished but not published; `90 Published raw` = published originals; `91 Published processed` = published exports. Each new major task becomes a topic folder with the next free two-digit prefix, created only in the lifecycle stages it needs; the same number follows it everywhere and an existing topic is never renumbered.

## Parallel work

Run everything that can be executed separately in a subagent. If a task splits into independent workstreams, dispatch them as separate agents in parallel rather than sequentially in one session. Examples include: reviewing different source documents, building separate deliverable packs, drafting different decks, and producing template guidance or other standalone supporting material.

The coordinating session keeps the decisions, naming, indexing and final assembly; agents get a self-contained brief with the exact files, conventions and output path. Do not duplicate work between the coordinator and an agent, and do not send two agents to the same output file.

## Workstream instructions

Folder-specific working instructions live in the workstream folder, not here. Every topic folder holds a pair: `WORKING_INSTRUCTIONS.md` for that topic's conventions, `WORKING_MEMORY.md` for what the topic has established and the sources it rests on. Before touching a topic, read both — currently {{TOPIC_LIST}}.

## Plans and tasks

Keep the plan of record in `tasks.md` at the repository root. It is the single place where open, in-progress and done work is tracked; do not scatter task lists across folder READMEs or per-project notes.

Read `tasks.md` at the start of a work session and update it as work moves: move items between Open, In progress and Done, and record the date and the output path when something lands.

When a new plan is agreed, write it into `tasks.md` before starting execution. Keep one line per task, with the owner agent or session where one exists.

Do not delete completed items; move them to Done with the date and the artefact path, so the history stays readable.

## Read before you write

Start with `tasks.md`, then `01 Processed intake/00_index.md` to see which processed sources exist, then the relevant topic in `01 Processed intake/` and that topic's `20 Working materials/<NN> <topic>/` folder — `WORKING_INSTRUCTIONS.md` first, then `WORKING_MEMORY.md`.

Never edit the source files in `00 Raw intake/`. They are the immutable record; if a source is wrong or superseded, add a note in the processed copy, not the original. The mem-mcp diary is likewise read-only — do not rewrite meeting entries there.

Processed intake is the working source. Cite and quote from `01 Processed intake/<NN> <topic>/*.md`, not from the raw Office files, because the Markdown is what the rest of the workspace links to. Add new sources through the intake route with the `processing-raw-intake` skill, mirroring the source basename and topic folder.

One source, one processed file: each raw document gets its own Markdown copy with the same basename under the matching topic in `01 Processed intake/`. Do not merge several sources into one file.

Templates are read-only. Copy a template into `20 Working materials/<NN> <topic>/` before building. Never edit `10 Templates/` files in place; propose a new version alongside instead.

Deliverable work lives under `20 Working materials/<NN> <topic>/`, not the repository root. Keep the built artefacts, the content Markdown and the build notes in the same folder so one folder explains itself; finished exports may be placed under `30 Completed/<NN> <topic>/`.

## Conventions to preserve

- Language split: keep each document in the language of its source; state the repo's actual split here.
- The `01 Processed intake` Markdown files are generated copies of raw sources. When a raw source changes, regenerate via the `processing-raw-intake` skill rather than hand-editing only the copy.
- `01 Processed intake/00_index.md` is the contents list for processed intake. Update it in the same change that adds, removes or renames a processed Markdown file, and keep each entry's description accurate.

## Operational gotchas

- Filename spaces and accents are common here — quote paths in shell commands.
- Read documents without opening an editor: `pdftotext -layout <file> -` for PDFs; parse DOCX XML with Python `zipfile` + `lxml` instead of `unzip` for untrusted files.
- Project identifiers used verbatim in documents: {{PROGRAM_ID}}; company contact: {{CONTACT}}.

## Document tooling

- Python: use {{PYTHON_ENV}} for document work; install `pypdf`, `pdfplumber`, `python-pptx`, `openpyxl`, `lxml`, `pillow` there if missing.
- Project skills vendored from `anthropics/skills` live in `.opencode/skills/` (`docx`, `pdf`, `pptx`, `xlsx`, `doc-coauthoring`). Update by re-copying the skill directory with its `LICENSE.txt`.
- Local skill `processing-raw-intake` turns new raw files into processed Markdown: mirror basename and topic folder, transcribe everything substantive, drop page numbers / running headers / decorative graphics, verify coverage before reporting done.
- Other tools: `soffice`/`libreoffice`, `pdftotext`, `pip` are typically available; `pandoc` and `npm`/`npx` may not be — use XML/LibreOffice fallbacks or install on demand.
```

### `tasks.md`

```markdown
# Tasks

Current plans and work items live here. Long-standing project rules stay in `AGENTS.md`.

## Open

- YYYY-MM-DD — Short task description — owner: <agent or session> — artefact: <expected path>

## In progress

## Done

- YYYY-MM-DD — Completed item — artefact: <path>
```

### `01 Processed intake/00_index.md`

```markdown
# Processed intake index

Entry point for processed sources. One raw document → one Markdown copy with the same basename, under the matching topic. Cite these files, not the raw originals. Update this index whenever a processed Markdown is added, removed or renamed.

## <NN> <Topic 1>

- `<basename>.md` — source: `00 Raw intake/<NN> <Topic 1>/<same basename>.<ext>` — one-line description of contents.

## <NN> <Topic 2>

- `<basename>.md` — source: `00 Raw intake/<NN> <Topic 2>/<same basename>.<ext>` — one-line description of contents.

## Conventions

- Raw sources in `00 Raw intake/` are immutable; regenerate the Markdown copy with `processing-raw-intake` when a source changes.
- Keep each entry's description accurate and mirror the source basename and topic.

Last updated: YYYY-MM-DD
```

### `20 Working materials/<NN> <topic>/WORKING_INSTRUCTIONS.md`

```markdown
# <Topic> — working instructions

Add only conventions specific to this topic here. Project-wide, long-standing instructions stay in the root `AGENTS.md`.

- <topic-specific rule, when one is known>
```

### `20 Working materials/<NN> <topic>/WORKING_MEMORY.md`

```markdown
# <Topic> — working memory

What this topic has established, and the source each item rests on. Do not restate project-wide rules here — they live in the root `AGENTS.md`. Keep it short and honest: an empty section beats an invented entry.

## Established

- <fact, decision or finding> — source: `01 Processed intake/<NN> <topic>/<basename>.md`
- <fact, decision or finding> — source: <named external source>, <URL>

## Open questions

- <question still unresolved, and what would resolve it>

## Sources

- `01 Processed intake/<NN> <topic>/<basename>.md`
- <named external source> — <URL>

Superseded entries are removed rather than kept as a log. This is working memory, not a task list: the plan of record is `tasks.md` at the repository root.

Last updated: YYYY-MM-DD
```

## Common mistakes

- **Creating README.md in every lifecycle folder** — the root `AGENTS.md` is the onboarding guide; extra READMEs split the rules.
- **Collapsing or renaming AGENTS.md sections** — the four governance sections and the read-order are what later agents rely on.
- **Inventing identifiers, contacts or tool paths** — leave a visible placeholder instead.
- **Pre-creating a topic folder in every lifecycle stage** — an empty folder is a claim about work that does not exist; create it when the first file lands there.
- **Renumbering or reusing a topic number** — numbers are assigned once, in creation order; a new topic takes the next free number so old links and citations keep resolving.
- **Numbering only one stage** — the prefix belongs to the topic, so it must be the same in `00`, `01`, `20`, `30`, `90` and `91`.
- **Putting task lists in AGENTS.md or folder READMEs** — `tasks.md` is the single plan of record.
- **Adding a file map to AGENTS.md** — the index and the read-order already say where things are; file maps go stale.
- **Filling topic WORKING_INSTRUCTIONS.md with invented conventions** — an empty stub is honest; real rules get added when the topic is worked on.
- **Using WORKING_MEMORY.md as a second task list or a source-less scratchpad** — every entry carries the source it rests on, and `tasks.md` stays the plan of record.
