# Using the Consulting Pack — deck content



Content plan for `Using-the-Consulting-Pack.pptx`: an explainer for consultants on the

[consultant-skills pack](https://github.com/gpapp/consultant-skills).



- **Template:** `10 Templates/00 Document Skillpack/Document-Skillpack.potx` (slide-free template pack from this repo)

- **Builder:** `build_deck.py` (python-pptx; layout chosen per slide, text in placeholders or cards)

- **Output:** `Using-the-Consulting-Pack.pptx`, 13 slides

- **Audience:** consultants who will install the pack and use it on engagements

- **Voice:** presentation-ready full sentences; short titles, the claim in the sub-head or card heading, no placeholder text

- **Design:** cards are dark blue→violet gradient panels (`#0A3A52` → `#1E2A6E` → `#3B1D66`, the template gradient darkened for text) with a `#565B7D` edge, coloured (cyan/blue gradient) icons circled in black with a white ring (Ø ≈1.5× the icon) so the thin glyphs pop, beside left-aligned headings, card heights measured from the text so they hug it; icons are thickened — the deck carries the SVG (stroke added in its own gradient, injected as `svgBlip`) with a dilated PNG fallback (`assets/icons-thick/` cache); slides 05, 06, 08 and 11 use the alternate feature card — large circled icon on the left, title and content padded to its right; the cover sits on one of the template's dark coloured artworks (`assets/cover-bg.png`, template `image10.png`) with white type; there are no section dividers



This file is the content record. The builder encodes the same text, so change both together:

edit here first, then mirror the change in `build_deck.py`.



---



## Slide 01 · Cover_Dark



**Title:** Consulting Pack

**Sub-title:** Eleven skills and two agents for consulting work

**Date:** DECEMBER 2026



## Slide 02 · Contents



**Title:** Contents



| # | Entry |

|---|---|

| 01 | Why: the problem |

| 02 | What it's for |

| 03 | What it delivers |

| 04 | In practice |

| 05 | How: install and set up |

| 06 | How: an engagement runs |















## Slide 03 · Title Only · cards (3)



**Title:** Why engagements start from zero



| Card | Body |

|---|---|

| Material is scattered | Client briefs, transcripts, decks and data arrive in scattered folders and downloads. Nobody can quickly find what exists, what version is current, or what a claim in the deck rests on - so every session starts by hunting for files instead of doing the work. |

| AI context resets every session | Each new AI session starts cold: the model does not know the client's documents, vocabulary, template or decisions, so the consultant re-explains the engagement every time. Worse, the AI fills the gaps with plausible generic text instead of the client's actual position. |

| Deliverables drift | Decks are built by hand from whatever template is at hand, research lands in chat without sources, and proposals are reinvented each time. The client sees inconsistency, and the consultant cannot show how a conclusion was reached - or reproduce it on the next engagement. |



## Slide 04 · Title Only · cards (3)



**Title:** What the pack is for



| Card | Body |

|---|---|

| Document management first | The pack starts as a governed document system for an engagement: raw client files go into intake untouched, and only cleaned Markdown copies move forward as the working source, so every deliverable can be traced back to the document it came from. |

| Skills that work the material | On top of that system sit eleven skills: turning raw sources into Markdown, setting up the repository, building decks on the client's template, packaging that template for reuse, and the commercial playbooks for proposals, retainers and account growth. |

| Agents and portability | Two agents do the heavy reading and searching in their own context, so your main session stays focused on decisions. Everything is plain files - one folder per skill with a SKILL.md - and the same pack runs in OpenCode and Claude Code under an MIT licence. |



## Slide 05 · Title Only · cards (2)



**Title:** Set up once: repo and template



| Card | Body |

|---|---|

| setup-document-repo | Creates the document-only repository for an engagement: lifecycle folders from raw intake to published output, AGENTS.md and tasks.md as the plan of record, and an intake index. Each topic then gets its own WORKING_INSTRUCTIONS.md and WORKING_MEMORY.md, with two-digit prefixes that are never renumbered. |

| pptx-template-processing | Turns a client's demonstration deck into a reusable template pack: a clean .potx with an editable slide-free .pptx twin, a layout and usage descriptor, and the extracted icon and brand assets. Because every fact is read from the deck's own XML, the same process works on any template, not just this one. |



## Slide 06 · Title Only · cards (2)



**Title:** Every day: intake and deck creation



| Card | Body |

|---|---|

| processing-raw-intake | Converts raw PDF, DOCX, PPTX and XLSX sources into clean Markdown in processed intake. It keeps one file per source with the same basename and topic folder, removes page numbers, running headers and decorative graphics, and checks that nothing substantive was lost before it reports done. |

| pptx-builder | Builds a PowerPoint deck from a Markdown plan onto a template from the templates folder. Slides are layout-driven, with card grids, kickers and chevrons where they belong; icons are chosen by concept from one family for the whole deck, and a check pass runs before rendering. |



## Slide 07 · Title Only · cards (7)



**Title:** What it delivers: commercial work



| Card | Body |

|---|---|

| conceptual-agreement | It gets buyer and consultant aligned before anything is proposed: what success looks like, how it will be measured, what budget is available, and who actually holds decision authority. |

| winning-proposal-architecture | It structures the proposal around the client's situation: objectives and measures first, then methodology, the roles involved, three fee tiers, and clear terms. |

| retainer-architecture | It turns a one-off project into recurring, outcome-anchored advice: scope is sold as access to the consultant, priced above project rates, with a term that keeps the relationship stable. |

| multi-threading-enterprise-deals | It maps the buying committee before outreach starts: the four to six roles involved, each person's influence and your access to them, and a sequence of touches that reaches all of them. |

| twelve-vector-account-expansion | It looks for the next openings after an engagement lands: twelve expansion vectors - horizontal, vertical, organizational and referral - turned into a practical touchpoint cadence. |

| linkedin-authority-system | It builds visible authority in a steady voice: a posting cadence supported by a keyword profile, and a deliberate mix of stories, frameworks and opinions rather than sales copy. |

| industry-objection-playbook | It answers 'you don't know our industry' head-on: cross-industry pattern recognition becomes the advantage, and a low-risk pilot proves it without asking for blind trust. |



## Slide 08 · Title Only · cards (2)



**Title:** What it delivers: subagents



| Card | Body |

|---|---|

| ai-mode | Grounded web research that runs in its own session, so the searching never crowds out the work you are doing. It expands your question into several searches, de-duplicates the results, prefers primary sources, and ranks them by relevance, authority and freshness. After one follow-up round it returns a short answer box and a ranked source table with inline citations, then deletes its scratch register - leaving you with evidence you can show, rather than assertions you cannot. |

| processing-raw-intake | The document-intake skill run as an agent: it takes one raw document and converts it into complete Markdown in a separate context. Long extractions, tables and page-by-page reading stay out of your main session; all you receive is the finished file in processed intake and a short report on what was converted and what, if anything, could not be read. That separation is the point - your conversation keeps its context for decisions, while the heavy reading happens elsewhere and comes back as a clean, citable source. |



## Slide 09 · Title Only · cards (6)



**Title:** What it delivers in practice



| Card | Body |

|---|---|

| Engagement vault | setup-document-repo puts the engagement in a governed vault, and the processing-raw-intake agent keeps feeding it: every brief, transcript and deck becomes traced, citable Markdown. |

| Client template pack | pptx-template-processing turns the client's own deck into a reusable pack - a clean .potx, an editable twin, a descriptor and an icon library - so every later deck starts from their layouts instead of a generic theme. |

| Proposal and pitch | conceptual-agreement aligns objectives, measures, budget and decision authority with the buyer; winning-proposal-architecture then structures the offer, and pptx-builder builds the deck that carries it. |

| Account growth | multi-threading-enterprise-deals maps the buying committee, twelve-vector-account-expansion finds the next openings, and linkedin-authority-system keeps the consultant visible between engagements. |

| Verified research | The ai-mode agent checks each important claim against primary sources and returns a ranked, cited source table, so nothing reaches a client deliverable on assertion alone. |

| Industry objection | industry-objection-playbook reframes limited sector experience as cross-industry pattern recognition, then proves it with a low-risk pilot instead of asking the client for blind trust. |



## Slide 10 · Title Only · cards (3)



**Title:** How to install and update



| Card | Body |

|---|---|

| Install | **[command box]** `install https://github.com/gpapp/consultant-skills` · Tell your harness to install the pack from that repository and it clones the repo and places every skill and agent where that harness expects to find them. |

| Update | **[command box]** `update consultant skills` · Ask the harness to update the pack and it pulls the latest version, then reinstalls the skills and agents the pack owns without touching anything else on your machine. |

| Where is it installed? | OpenCode keeps personal skills in ~/.config/opencode/skills/\<id\>/ and agents in ~/.config/opencode/agents/\<id\>.md. Restart OpenCode after installing and it discovers each SKILL.md and its description automatically. · Claude Code mirrors the same layout under ~/.claude/skills/ and ~/.claude/agents/, with the agent front matter converted to the fields Claude Code expects. · A skill placed in a project's own .opencode/skills folder always takes precedence over the personal copy, which is how a project overrides a shared skill locally. |



## Slide 11 · Title Only · cards (2)



**Title:** Initialize a document repo

**Kicker:** HOW TO INITIALIZE



**Left card:** What it creates



- It creates the lifecycle folders that carry a document from raw intake through working materials and completed work to published output, so every file has a named stage.

- It writes AGENTS.md as the working rules for the repo and tasks.md as the plan of record, and it indexes the processed sources so anyone can find what exists and what is still open.

- Every topic gets its own WORKING_INSTRUCTIONS.md for conventions and WORKING_MEMORY.md for what has been established and the sources it rests on.

- Topics take two-digit prefixes in creation order and are never renumbered, so references from earlier work stay valid as the repo grows.



**Right card:** What it is for



- It gives one engagement one vault: briefs, transcripts, templates and deliverables live in one governed tree instead of scattered folders and downloads.

- Raw sources stay immutable as the evidence; the processed Markdown copy is the working source everyone reads, cites and builds from.

- Deliverables move visibly from working materials to completed to published, so work in progress is never confused with work that has been issued.

- Nothing in the structure assumes a client, a language or a house style, and no company facts are invented to fill the templates - the repo records what is known and leaves the rest open.



## Slide 12 · Title Only · cards (5)



**Title:** How an engagement runs



| Card | Body |

|---|---|

| 1 · Intake | Drop the client's raw documents into intake and run the intake skill or its agent. Every PDF, DOCX, PPTX or XLSX becomes one Markdown file in processed intake, with page numbers and running headers stripped and coverage checked - and the raw originals are never edited. |

| 2 · Template | Turn the client's existing deck into a template pack before writing anything new: a clean .potx with an editable slide-free .pptx twin, a layout and usage descriptor, and the icon and brand assets in a browsable library. Every deck that follows starts from the same layouts, colours and type. |

| 3 · Research | While the template is being prepared, send the open questions to the ai-mode agent. It searches the web, prefers primary sources, and returns a ranked source table with inline citations, so the claims in the deck rest on evidence you can show the client. |

| 4 · Build | Write the argument as Markdown and let pptx-builder lay it out on the template: real layouts, card grids, kickers and chevrons, with icons resolved by concept from a single family for the whole deck. A check pass runs before rendering, and the result stays editable in PowerPoint. |

| 5 · Shape the deal | Agree the objectives, measures, budget and decision authority with the buyer first. Only then structure the proposal itself - situation, objectives, methodology, roles, fee tiers and terms - so the commercial conversation is settled before anyone produces slides. |



## Slide 13 · Thank_you



**Title:** For more information

**Contact block:** Contact · Gergely Papp · Consulting Skills Pack · github.com/gpapp/consultant-skills

**Closing line:** Clone the repository, run the installer for your harness, and start your next engagement with the intake skill and a governed document repo.


