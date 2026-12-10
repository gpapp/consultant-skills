---
name: processing-raw-intake
description: Use when converting raw source documents (PDF, DOCX, PPTX, XLSX) in a raw intake folder into Markdown in processed intake, especially when every detail must survive but page numbers, running headers/footers, and decorative graphics must not.
---

# Processing Raw Intake

> Consulting skills reference: [gpapp/consultant-skills](https://github.com/gpapp/consultant-skills).

## Overview

Processed intake is the usable source of truth: one Markdown file per raw document, mirroring the raw folder's topic subfolders. Core principle: **completeness beats prettiness** — every substantive fact, figure, source attribution, table cell, and clause survives; only page numbers, boilerplate headers/footers, and meaningless decoration are dropped.

## When to Use

- A raw intake folder holds PDFs, Word files, slides, or spreadsheets that need to become readable, searchable Markdown.
- A processed copy must be complete enough to replace re-opening the original.
- Diagrams, timelines, and workflows appear alongside explanatory text.

Do not use for editing the original document or for merely reading one file.

## Quick Reference

| Source | Extraction | Drop | Keep |
|---|---|---|---|
| PDF | `pdftotext -layout` + pypdf/pdfplumber for tables | repeated footer bands, running heads, page numbers | titles, figures **with their source lines**, workflow/timeline labels |
| DOCX | Python `zipfile` + `lxml` on `word/document.xml` | footer page numbers, empty header boilerplate | every paragraph and table cell, including footnotes if substantive |
| PPTX/XLSX | `python-pptx` / `openpyxl` | slide masters, decorative shapes | all text, notes, cell values |

Graphics: render pages (`pdfimages -list`, `pdftoppm`) and inspect. Represent a diagram that encodes meaning — pipeline, timeline, decision flow — as an ordered list or table using its own labels. Omit logos, icons, gradients, and repeated banners. Never paste an image whose information already appears as text.

## Implementation

1. Inventory raw files and the processed topic folders. Mirror the source basename so the pair is traceable; do not invent a friendlier name.
2. Extract in document order. For DOCX, iterate `word/document.xml` body children; join all `<w:t>` inside a paragraph (Word fragments runs); emit each table row as `| cell | cell |`, joining internal cell paragraphs with `<br>`. Use Python `zipfile`, never `unzip`, for untrusted files.
3. Write one MD per source under `01 Processed intake/<NN> <topic>/`, reusing the topic folder's existing name and prefix. Create that folder only when the first source for the topic is processed. If no topic folder exists yet, assign the next free two-digit creation-order prefix by scanning `00 Raw intake/`, `01 Processed intake/`, `20 Working materials/`, `30 Completed/`, `90 Published raw/` and `91 Published processed/` for the highest used prefix; never reuse or renumber an existing topic. Preserve the source language, table structure, numbered steps, and exact figures/attributions. Preserve source typos and contradictions; do not silently harmonize documents against each other.
4. Verify before claiming done: for DOCX, check every source paragraph/cell appears in the MD; for PDFs, check token coverage after excluding header/footer lines. Report the counts and fix gaps.

Worked example — a two-column Word cell becomes:

```markdown
| Field | Value |
|---|---|
| Cégnév: | Nemzeti Innovációs Ügynökség Nonprofit Zrt. |
| Adószáma: | 26231019-2-42 |
```

## Common Mistakes

- **Summarising instead of transcribing** — "all information" means all clauses, not the gist.
- **Renaming output files** — breaks traceability to the raw source.
- **Flattening tables into prose** — loses machine-readable structure.
- **Embedding every image** — decoration is not information; named workflows are.
- **Including page-number footers** — the main thing the processed copy should improve on.
- **Skipping verification** — a missing clause is invisible until someone re-opens the PDF.
