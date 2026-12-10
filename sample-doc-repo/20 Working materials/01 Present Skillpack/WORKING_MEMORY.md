# 01 Consultant Skills Pack — working memory

What this topic has established, and the source each item rests on. Project-wide rules live in the root `AGENTS.md`; topic conventions in `WORKING_INSTRUCTIONS.md`.

## Established

- The consulting pack is `gpapp/consultant-skills`: 11 skills and 2 agents, plain files, MIT (c) 2026 Gergely Papp; the seven commercial playbooks are imported from `peterod99/consultant-skills` and keep their own LICENSE per folder.
- Explainer deck generated: `Using-the-Consulting-Pack.pptx` (13 slides) via `build_deck.py` on the 16:9 dark template.
- Skills: `processing-raw-intake`, `setup-document-repo`, `pptx-builder`, `pptx-template-processing`, `multi-threading-enterprise-deals`, `twelve-vector-account-expansion`, `linkedin-authority-system`, `winning-proposal-architecture`, `retainer-architecture`, `conceptual-agreement`, `industry-objection-playbook`.
- Agents: `ai-mode` (grounded web research with a scratch source register) and `processing-raw-intake` (document to Markdown in a child context).
- Install targets: OpenCode `~/.config/opencode/skills/<id>/` and `~/.config/opencode/agents/<id>.md`; Claude Code `~/.claude/skills/<id>/` and `~/.claude/agents/<id>.md`. The installer only replaces what the pack owns.
- Source of truth for content: the repo README and each skill's `SKILL.md` at the repository root.

## Decisions

- Build with python-pptx directly on the slide-free template pack rather than through `pptx-builder`: that compiler's declarative bases are hard-coded for a specific template family, and its render step needs LibreOffice, which is absent here.
- Visual QA by exporting PNGs through LibreOffice (PowerPoint COM not available in this environment).
- Dark-mode branding on a 16:9 template with reduced font sizes; 13-slide explainer: cover, contents, and 11 content slides.
- Card slides now render actual rounded card panels with Feather icons (white PNG fallbacks) mapped per card title.

## Sources

- Repository root (README, skills, agents).
- `10 Templates/00 Document Skillpack/Document-Skillpack-template-guidance.md`.
- `skills/pptx-template-processing/references/pptx-layout-conventions.md`.

