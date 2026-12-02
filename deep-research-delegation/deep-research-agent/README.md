# Deep Research Agent

A local deep-research CLI. It queries the Gemini API with Google's `google_search`
grounding tool, expands the question iteratively using model-proposed follow-ups,
and compiles a cited Markdown report.

Project code lives in this folder; install and run from here.

## Install

Use the project virtualenv Python (`~/.venvs/lc-security/bin/python`).

```bash
cd "20 Working materials/Deep research agent"
~/.venvs/lc-security/bin/python -m pip install -e .
```

For tests/dev tools:

```bash
~/.venvs/lc-security/bin/python -m pip install -e ".[dev]"
```

Verify the environment:

```bash
~/.venvs/lc-security/bin/python -m deepresearch doctor
# or, if the venv bin is on PATH:
dr doctor
```

No browser or Chromium binary is required.

## Usage

One-shot research:

```bash
dr research "phishing detection techniques" --depth 2 --max-queries 20
# output: reports/phishing-detection-techniques-<timestamp>.md
```

Options:

| Option | Description |
|---|---|
| `--depth` | Expansion depth (default 2) |
| `--max-queries` | Maximum queries per run (default 20) |
| `--model` | Gemini model (default `gemini-3.5-flash-lite`) |
| `--out` | Output file path |

Interactive session (multi-turn chat via Gemini):

```bash
dr session
```

REPL commands: `search <q>`, `follow <q>`, `export [file]`, `exit`.

If the `dr` entrypoint is not on your PATH, use
`~/.venvs/lc-security/bin/python -m deepresearch ...`.

## Doctor

`dr doctor` runs environment checks:

- `api-key` — Gemini API key present
- `gemini-model` — model reachable
- `grounding-tool` — `google_search` grounding tool available

## Environment variables

| Variable | Default | Description |
|---|---|---|
| `GEMINI_API_KEY` (or `GOOGLE_API_KEY` / `GOOGLE_GENAI_API_KEY`) | (none) | Gemini API key |
| `DEEPRESEARCH_MODEL` | `gemini-3.5-flash-lite` | Gemini model name |
| `DEEPRESEARCH_MAX_QUERIES` | `20` | Max queries per run |
| `DEEPRESEARCH_DEPTH` | `2` | Expansion depth |
| `DEEPRESEARCH_OUTPUT_DIR` | `reports` | Output directory |
| `DEEPRESEARCH_MIN_DELAY` | `5` | Minimum seconds between requests |

CLI options override environment values when provided.

Configuration is loaded from `.env` files and `~/.secrets/gemini-key`:

- `.env` files are searched in (lowest to highest precedence): the workspace root,
  the parent of the current working directory, the project folder, and the current
  working directory. Later files override earlier ones.
- If no API key is found in the environment or `.env`, `~/.secrets/gemini-key` is
  read (a raw key or a `KEY=VALUE` line).

## Terms of Service / privacy notes

This tool uses Google's `google_search` grounding feature through the Gemini API.
Your queries are sent to Google's Gemini service and grounded against Google
Search results; Google's Terms of Service and data/privacy policies apply. It is
not affiliated with or endorsed by Google.

- Requires a Gemini API key; no browser automation or scraping is performed.
- No CAPTCHA solving and no login/account automation are performed.
- Be mindful of quota and rate limits; defaults are conservative.
- You are responsible for how you use the generated reports and for compliance
  with the sites cited.

## Troubleshooting

- `api-key` FAIL: set `GEMINI_API_KEY` or create `~/.secrets/gemini-key`.
- `gemini-model` / `grounding-tool` FAIL: check the model name and your API
  quota/permissions.
- Empty answers: expected for some queries; check model name and query wording.
- Module not found: ensure you installed with `pip install -e .` from this folder
  using the venv Python.