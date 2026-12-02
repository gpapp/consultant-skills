---
name: deep-research-delegation
description: Use when a client deliverable needs fresh, citable web evidence that splits into two or more independent questions. Delegates question-by-question research to the bundled deepresearch CLI (Gemini API with Google Search grounding), then assembles a single evidence pack with cited reports, blocks and limits recorded. Not for single-question lookup, general browsing, or LLM-written answers.
---

# Deep Research Delegation

## Overview

The coordinator owns decomposition, naming and final assembly; each subagent owns exactly one research question and one report file. The Gemini API with Google Search grounding is the only evidence source — no UI automation, no challenge solving, no login automation, no full-page fetching, no LLM synthesis.

## When to use

- A deliverable needs cited, current evidence across several independent sub-questions.
- Research can run in parallel and each answer must stay traceable to its own report.
- A run is blocked or rate-limited and the work must stop cleanly, not be retried aggressively.

Do not use for one quick lookup, for general web browsing, or to produce an answer the CLI did not find.

## Before you dispatch

1. Use the bundled CLI at `<this skill folder>/deep-research-agent/` (`pyproject.toml`, `src/deepresearch/`, `tests/`). If it is absent, the pack is incomplete — report that instead of guessing a path or scanning outside the workspace.
2. Set up once with the active Python: from the bundled folder, create a virtual environment and run `<python> -m pip install -e .`. Resolve `<python>` to the absolute interpreter path of that environment before writing briefs. Supply `GEMINI_API_KEY` (or `GOOGLE_API_KEY` / `GOOGLE_GENAI_API_KEY`) through the environment or a `.env` file in the CLI project folder or workspace root; never print or commit the key. Then run `<python> -m deepresearch doctor` and check `api-key`, `gemini-model`, and `grounding-tool`. If `api-key` fails, obtain a key before dispatching; do not let agents retry a missing key.
3. Split the topic into independent questions. Give each a stable slug and a unique report path under the deliverable's working folder.
4. Decide the output folder for the assembled evidence pack (in a document repo, `20 Working materials/<topic>/`).

## The delegation contract

Dispatch one `general` subagent per sub-question, all in one parallel block. No nested subagents. Each brief must contain:

- absolute bundled CLI folder and Python command: `<python> -m deepresearch research "<question>" --depth <N> --max-queries <M> --out "<unique-report-path>"`, run from `<this skill folder>/deep-research-agent/`;
- the exact question and the unique output path — no shared output file;
- API key handling: the key comes from the environment or `.env`; never print or commit it; if it is missing, record the block and stop;
- scope all filesystem reads/searches to the CLI project and the output folder; no `find`/`grep` on `/`;
- no `websearch`, `webfetch`, API keys in prompts, LLM synthesis, substitute sources, or retry storms;
- write only the assigned report (and an optional short status note), never `tasks.md`, `AGENTS.md` or another agent's file;
- return status, command, output path, and any block/failure verbatim.

On a block, quota error, empty answer, or missing key, keep the report stub, record the failure, and stop; do not retry aggressively.

## Assembly

Read every returned report. Verify each file exists, is non-empty, and starts with `# Deep Research`. Build one evidence pack with a section per question, its report path, the answer text, cited sources, and a limits section that records every block, empty answer, and unverified claim. Cite only what a report contains; do not invent links, customers, or performance claims. The coordinator alone updates `tasks.md` when the repository's rules require it.

## Rationalizations to reject

| Excuse | Reality |
|---|---|
| "Fast result means one pass, no subagents" | Parallelism is how you go fast; one pass serialises independent work. |
| "The API failed, so I'll use other sources" | Substitute sources are a different evidence tier; record the failure and ask for a key or quota change. |
| "One more retry with a different delay will work" | On a block or quota error, stop. Aggressive retries breach the tool's guardrails. |
| "I'll tidy the repo's task list while I'm here" | Research agents touch only their assigned report; governance files are the coordinator's. |

## Red flags — STOP

- Fewer subagents than independent questions.
- Two agents writing the same file.
- A report path that is not unique, or a report assembled from memory instead of files.
- Any `find`/`grep` outside the workspace, any web search outside the CLI, any nested subagent.
- Printing or committing an API key.

## Common mistakes

- Passing a vague brief without the exact command and output path.
- Letting an agent decide its own question wording or output location.
- Treating an empty answer as a failed run; the report already records available evidence.
- Hiding a block in prose instead of recording it in the pack's limits section.
- Forgetting to run `doctor` before dispatch.