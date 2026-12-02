# Deep Research Agent

A local, no-API deep-research CLI. It drives a real browser against Google,
extracts Google's own AI answers (AI Overviews / AI Mode), expands the question
iteratively using "People Also Ask" and "Related searches", and compiles a cited
Markdown report. No API keys, no LLM, no CAPTCHA solving.

Project code lives in this folder; install and run from here.

## Install

Use any Python 3.11+ environment. From this folder:

```bash
python -m venv .venv
.venv/bin/python -m pip install -e .
.venv/bin/python -m playwright install chromium
```

For tests/dev tools:

```bash
.venv/bin/python -m pip install -e ".[dev]"
```

Resolve the absolute interpreter path (`.venv/bin/python` on POSIX, `.venv\Scripts\python.exe` on Windows) and pass it to delegating agents as `<python>`.

Verify the environment:

```bash
.venv/bin/python -m deepresearch doctor
# or, if the venv bin is on PATH:
dr doctor
```

## Usage

One-shot research:

```bash
dr research "phishing detection techniques" --depth 2 --max-queries 20
# output: reports/phishing-detection-techniques.md
```

Options:

| Option | Description |
|---|---|
| `--depth` | Expansion depth (default 2) |
| `--max-queries` | Maximum queries per run (default 20) |
| `--proxy` | Proxy URL (overrides env) |
| `--headless` / `--no-headless` | Headless browser (default headless) |
| `--out` | Output file path |
| `--locale` | Locale (default `en`) |

Interactive session (keeps one browser context):

```bash
dr session
```

REPL commands: `search <q>`, `follow <q>` (new query in the same browser session; does not resume Google's AI Mode thread), `export [file]`, `exit`.

If the `dr` entrypoint is not on your PATH, use `.venv/bin/python -m deepresearch ...`.

## Doctor

`dr doctor` runs environment checks:

- `playwright` — importable
- `chromium-binary` — browser binary present
- `google-reachable` — Google loads and is not blocked

A blocked result (`google-reachable: FAIL`) usually means Google detected
unusual traffic from your IP. Use a proxy (see below) or run from a
residential IP.

## Proxy

Configure via CLI or environment:

```bash
dr research "topic" --proxy http://user:pass@host:port
# or
export DEEPRESEARCH_PROXY=http://host:port
```

Environment variables:

| Variable | Default | Description |
|---|---|---|
| `DEEPRESEARCH_PROXY` | (none) | Proxy URL passed to Playwright |
| `DEEPRESEARCH_LOCALE` | `en` | Browser locale |
| `DEEPRESEARCH_HL` | `en` | Google `hl` parameter |
| `DEEPRESEARCH_GL` | `us` | Google `gl` parameter |
| `DEEPRESEARCH_HEADLESS` | `true` | Headless mode |
| `DEEPRESEARCH_MIN_DELAY` | `5` | Minimum seconds between requests; actual gap is randomized up to 2× this value |
| `DEEPRESEARCH_MAX_QUERIES` | `20` | Max queries per run |
| `DEEPRESEARCH_DEPTH` | `2` | Expansion depth |
| `DEEPRESEARCH_OUTPUT_DIR` | `reports` | Output directory |

CLI options override environment values when provided.

Notes:

- A residential proxy is strongly recommended; datacenter IPs are frequently blocked.
- Rate limits are conservative: each gap is randomized between `DEEPRESEARCH_MIN_DELAY` and twice that value (default 5–10s), so the cadence is not a fixed bot signature. Do not lower the minimum aggressively.
- When a proxy is configured, the CONSENT cookie is not pre-seeded; the consent wall is
  still auto-accepted in-browser.

## Terms of Service warning

This tool automates a real browser against Google Search. Use it responsibly and
in accordance with Google's Terms of Service and applicable law. It is not
affiliated with or endorsed by Google.

- No CAPTCHA solving and no login/account automation are performed.
- On a block (`/sorry/`, "unusual traffic", CAPTCHA), the tool stops and reports
  the block instead of retrying aggressively.
- Conservative defaults (rate limits, query caps) are intentional; do not use it
  to hammer Google or to scrape at scale.
- You are responsible for how you use the generated reports and for compliance
  with the sites you research.

## Selector maintenance

Google's DOM changes frequently. All selectors are centralized in
`src/deepresearch/selectors.py`; update that file only when selectors drift.

- Unit tests in `tests/` (extractors against saved HTML fixtures) do not need
  network access: `.venv/bin/python -m pytest`.
- Network-gated tests are skipped by default (`-m 'not network'`).
- AI Overviews are optional: a query without an AI Overview is not a failure;
  the report records available evidence (PAA, related searches, organic snippets).
- Playwright is declared as `>=1.40` in `pyproject.toml` (not version-pinned).

## Troubleshooting

- `chromium-binary` FAIL: run `.venv/bin/python -m playwright install chromium`.
- Blocked by Google: set `DEEPRESEARCH_PROXY` to a residential proxy, increase
  `DEEPRESEARCH_MIN_DELAY`, or run from a different IP.
- Empty AI Overview: expected for some queries/locales; check `hl`/`gl`/locale.
- Module not found: ensure you installed with `pip install -e .` from this folder
  using the venv Python.
