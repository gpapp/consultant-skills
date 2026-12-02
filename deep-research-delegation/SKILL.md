---
name: deep-research-delegation
description: Use when a client deliverable needs fresh, citable web evidence that splits into two or more independent questions, or when "deep research", "gather evidence", "Google AI Overviews", "AI Mode", or a blocked/hammering Google run comes up. Delegates question-by-question research to the local deepresearch CLI through parallel subagents; not for single-question lookup, general browsing, or LLM-written answers.
---

# Deep Research Delegation

## Overview

The coordinator owns decomposition, naming and final assembly; each subagent owns exactly one research question and one report file. Google's own AI answers are the only evidence source — no API, no LLM synthesis, no full-page fetching, no CAPTCHA solving.

## When to use

- A deliverable needs cited, current evidence across several independent sub-questions.
- Research can run in parallel and each answer must stay traceable to its own report.
- Google blocks or rate-limits a run and the work must stop cleanly, not be retried aggressively.

Do not use for one quick lookup, for general web browsing, or to produce an answer the CLI did not find.

## Before you dispatch

1. Use the bundled CLI at `<this skill folder>/deep-research-agent/` (`pyproject.toml`, `src/deepresearch/`, `tests/`). If it is absent, the pack is incomplete — report that instead of guessing a path or scanning outside the workspace.
2. Set up once with the active Python: from the bundled folder, `<python> -m pip install -e .` and `<python> -m playwright install chromium`. Resolve `<python>` to the absolute interpreter path of that environment (for example `<bundled CLI>/.venv/bin/python`) before writing briefs. Then run `<python> -m deepresearch doctor` and check `google-reachable`. If blocked, get a `DEEPRESEARCH_PROXY` before dispatching; do not let agents retry.
3. Split the topic into independent questions. Give each a stable slug and a unique report path under the deliverable's working folder.
4. Decide the output folder for the assembled evidence pack (in a document repo, `20 Working materials/<topic>/`).

## The delegation contract

Dispatch one `general` subagent per sub-question, all in one parallel block. No nested subagents. Each brief must contain:

- absolute bundled CLI folder and Python command: `<python> -m deepresearch research "<question>" --depth <N> --max-queries <M> --out "<unique-report-path>"`, run from `<this skill folder>/deep-research-agent/`;
- the exact question and the unique output path — no shared output file;
- proxy env if configured, and the rule: one run only; on `/sorry/`, "unusual traffic" or CAPTCHA, keep the stub, report the block, do not retry;
- scope all filesystem reads/searches to the CLI project and the output folder; no `find`/`grep` on `/`;
- no `websearch`, `webfetch`, API keys, LLM synthesis, CAPTCHA solving, login automation, or substitute sources;
- write only the assigned report (and an optional short status note), never `tasks.md`, `AGENTS.md` or another agent's file;
- return status, command, output path, and any block/failure verbatim.

## Assembly

Read every returned report. Verify each file exists, is non-empty, and starts with `# Deep Research`. Build one evidence pack with a section per question, its report path, the answer text, cited sources, and a limits section that records every block, absent AI Overview, and unverified claim. Cite only what a report contains; do not invent links, customers, or performance claims. The coordinator alone updates `tasks.md` when the repository's rules require it.

## Rationalizations to reject

| Excuse | Reality |
|---|---|
| "Fast result means one pass, no subagents" | Parallelism is how you go fast; one pass serialises independent work. |
| "Google blocked, so I'll use other sources" | Substitute sources are a different evidence tier; record the block and ask for a proxy. |
| "One more retry with a different delay will work" | On a block, stop. Agg retries breach the tool's ToS guardrails. |
| "I'll tidy the repo's task list while I'm here" | Research agents touch only their assigned report; governance files are the coordinator's. |

## Red flags — STOP

- Fewer subagents than independent questions.
- Two agents writing the same file.
- A report path that is not unique, or a report assembled from memory instead of files.
- Any `find`/`grep` outside the workspace, any web search outside the CLI, any nested subagent.

## Common mistakes

- Passing a vague brief without the exact command and output path.
- Letting an agent decide its own question wording or output location.
- Treating "no AI Overview" as a failed run; the report already records other evidence.
- Hiding a block in prose instead of recording it in the pack's limits section.
