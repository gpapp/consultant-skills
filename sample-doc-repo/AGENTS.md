# AGENTS.md

## What this repo is

Document-only repository for **Sample Document Repository** (sample document workspace for the consultant-skills pack). Raw source files, generated Markdown copies in processed intake, templates, and working deliverables; no code, manifests, tests, build/lint config, or CI. `AGENTS.md` and `.opencode/` stay at the root.

## Folder layout

Seven numbered lifecycle folders, organised by topic: 00 Document Skillpack (not every folder has every topic yet). `00 Raw intake` = unprocessed inbox; `01 Processed intake` = cleaned source ready for use, indexed in `01 Processed intake/00_index.md`; `10 Templates`; `20 Working materials`; `30 Completed` = finished but not published; `90 Published raw` = published originals; `91 Published processed` = published exports. Each new major task becomes a topic folder with the next free two-digit prefix, created only in the lifecycle stages it needs; the same number follows it everywhere and an existing topic is never renumbered.

## Parallel work

Run everything that can be executed separately in a subagent. If a task splits into independent workstreams, dispatch them as separate agents in parallel rather than sequentially in one session.

The coordinating session keeps the decisions, naming, indexing and final assembly; agents get a self-contained brief with the exact files, conventions and output path. Do not duplicate work between the coordinator and an agent, and do not send two agents to the same output file.

## Workstream instructions

Folder-specific working instructions live in the workstream folder, not here. Every topic folder holds a pair: `WORKING_INSTRUCTIONS.md` for that topic's conventions, `WORKING_MEMORY.md` for what the topic has established and the sources it rests on. Before touching a topic, read both — currently 00 Document Skillpack.

## Plans and tasks

Keep the plan of record in `tasks.md` at the repository root. It is the single place where open, in-progress and done work is tracked; do not scatter task lists across folder READMEs or per-project notes.

## Read before you write

Start with `tasks.md`, then `01 Processed intake/00_index.md` to see which processed sources exist, then the relevant topic in `01 Processed intake/` and that topic's `20 Working materials/<NN> <topic>/` folder — `WORKING_INSTRUCTIONS.md` first, then `WORKING_MEMORY.md`.

Never edit the source files in `00 Raw intake/`. They are the immutable record; if a source is wrong or superseded, add a note in the processed copy, not the original.

Processed intake is the working source. Cite and quote from `01 Processed intake/<NN> <topic>/*.md`, not from the raw Office files.

One source, one processed file: each raw document gets its own Markdown copy with the same basename under the matching topic in `01 Processed intake/`. Do not merge several sources into one file.

Templates are read-only. Copy a template into `20 Working materials/<NN> <topic>/` before building. Never edit `10 Templates/` files in place; propose a new version alongside instead.

Deliverable work lives under `20 Working materials/<NN> <topic>/`, not the repository root.

## Conventions to preserve

- Language split: keep each document in the language of its source.
- The `01 Processed intake` Markdown files are generated copies of raw sources. When a raw source changes, regenerate via the `processing-raw-intake` skill rather than hand-editing only the copy.
- `01 Processed intake/00_index.md` is the contents list for processed intake. Update it in the same change that adds, removes or renames a processed Markdown file.

## Operational gotchas

- Filename spaces and accents are common here — quote paths in shell commands.
- Read documents without opening an editor: `pdftotext -layout <file> -` for PDFs; parse DOCX XML with Python `zipfile` + `lxml` instead of `unzip` for untrusted files.

## Document tooling

- Python: use /tmp/opencode/venv for document work; install `pypdf`, `pdfplumber`, `python-pptx`, `openpyxl`, `lxml`, `pillow` there if missing.
- Local skill `processing-raw-intake` turns new raw files into processed Markdown.
