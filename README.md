# Hermes Skills — productivity

**26 skills · 11.5 MB** — every skill from the `productivity` category of a Hermes Agent profile's skills directory, published as a standalone repository.

Part of the [**hermes-skills**](https://github.com/Ali-kahnamoye/hermes-skills) archive, which holds all categories in one place.

> Skills for document creation, presentations, spreadsheets, and other productivity workflows.

Each folder is a complete skill: the `SKILL.md` the agent reads, plus whatever that skill needs at
runtime — reference files, scripts, templates and assets. Nothing is summarised or trimmed.

## Install

```bash
# Linux / macOS / Git Bash
./install.sh                 # every skill in this repository
./install.sh archify         # just one
```

```powershell
# Windows / PowerShell
pwsh -File ./install.ps1
pwsh -File ./install.ps1 -Name archify,remotion
```

Skills are copied to `<skills-dir>/productivity/<skill>/` under the Hermes skills directory —
`%LOCALAPPDATA%\hermes\skills` on Windows, `~/.hermes/skills` elsewhere. Set `HERMES_SKILLS` to
point at a different directory. Restart Hermes (or start a new session) to pick them up.

## Layout

```
skills/productivity/<skill-name>/
├── SKILL.md        # frontmatter (name / description / tags) + the instructions
├── references/     # long-form references the SKILL.md points to
├── scripts/        # executables the skill runs
├── templates/      # ready-made templates
└── assets/         # images, fonts, sample data
```

## Skills

| Skill | What it covers | Size |
|---|---|---:|
| [`arxiv-paper-writer`](skills/productivity/arxiv-paper-writer/) | Write LaTeX ML/AI review articles for arXiv using the IEEEtran template and verified BibTeX citations. Use when writing, planning, or continuing an… | 385 KB |
| [`composio`](skills/productivity/composio/) | Route and complete Composio work across Composio For You and Composio Platform. Use when the user mentions Composio; wants an agent to use apps such… | 40 KB |
| [`discord-server-builder`](skills/productivity/discord-server-builder/) | Build and configure Discord servers via the bot API. | 35 KB |
| [`doc-coauthoring`](skills/productivity/doc-coauthoring/) | Guide users through a structured workflow for co-authoring documentation. Use when user wants to write documentation, proposals, technical specs,… | 15 KB |
| [`docflow-presentations-and-docs-skill`](skills/productivity/docflow/) | DocFlow - Presentations and Docs Skill. Agent-agnostic office automation for DOCX/XLSX/PDF/PPTX with bilingual guidance (English/Español). | 6.8 MB |
| [`document-to-action-items`](skills/productivity/document-to-action-items/) | Extract cited obligations, deadlines, tasks from documents. | 4 KB |
| [`google-workspace`](skills/productivity/google-workspace/) | Gmail, Calendar, Drive, Docs, Sheets via gws CLI or Python. | 88 KB |
| [`job-application-assessments`](skills/productivity/job-application-assessments/) | Use when completing a hiring exercise or application. | 11 KB |
| [`litprog`](skills/productivity/litprog/) | Literate programming: .lit.md with prose, diagrams, tangling code. | 50 KB |
| [`live-dashboard`](skills/productivity/live-dashboard/) | Build self-updating dashboards from live sources. | 8 KB |
| [`maps`](skills/productivity/maps/) | Geocode, POIs, routes, timezones via OpenStreetMap/OSRM. | 52 KB |
| [`marp-slide`](skills/productivity/marp-slide/) | Create professional Marp presentation slides with 7 beautiful themes (default, minimal, colorful, dark, gradient, tech, business). Use when users… | 86 KB |
| [`meeting-action-items`](skills/productivity/meeting-action-items/) | Turn meeting notes into cited decisions, owners, tickets. | 4 KB |
| [`microsoft-office`](skills/productivity/microsoft-office/) | Create, read, and edit Word, PowerPoint, and Excel files. | 247 KB |
| [`odl-pdf`](skills/productivity/odl-pdf/) | Procedure for extracting structured data from PDFs with opendataloader-pdf (ODL) correctly: read the installed tool's own help to discover its… | 89 KB |
| [`pdf`](skills/productivity/pdf/) | PDF files: create, read, merge, fill, OCR, edit text. | 109 KB |
| [`persian-academic-report-writing`](skills/productivity/persian-academic-report-writing/) | Write Persian academic reports in university format. | 31 KB |
| [`persian-image-pdf-to-markdown`](skills/productivity/persian-image-pdf-to-markdown/) | Use when image-only (Persian) PDFs need md/txt. | 13 KB |
| [`persian-seminar-deck`](skills/productivity/persian-seminar-deck/) | Persian seminar PowerPoint decks (RTL, fixed template). | 1015 KB |
| [`pptx`](skills/productivity/pptx/) | Use this skill any time a .pptx or .potx file is involved in any way — as input, output, or both. This includes: creating slide decks, pitch decks,… | 1.1 MB |
| [`product-price-monitor`](skills/productivity/product-price-monitor/) | Watch product, flight, or listing prices; alert on target. | 4 KB |
| [`seo-geo-content-workflow`](skills/productivity/seo-geo-content-workflow/) | Use when building SEO/GEO content: brief to publish. | 23 KB |
| [`teams-meeting-pipeline`](skills/productivity/teams-meeting-pipeline/) | Teams meeting summaries, job replay, Graph subscriptions. | 7 KB |
| [`virastar`](skills/productivity/virastar/) | Use when auditing or editing Persian academic writing. | 213 KB |
| [`weekly-review-planning`](skills/productivity/weekly-review-planning/) | Weekly reset: commitments, stalled work, next-week plan. | 4 KB |
| [`xlsx`](skills/productivity/xlsx/) | Use this skill any time a spreadsheet file is the primary input or output. This means any task where the user wants to: open, read, edit, or fix an… | 1.1 MB |

## Updating this repository

```bash
./tools/sync.sh        # re-copy this category from the live profile, rebuild README + index.json
```

```powershell
pwsh -File ./tools/sync.ps1
```

## Licensing

Every skill keeps its own `author`, `license` and `source` fields in its `SKILL.md` frontmatter.
This repository only packages them; it does not relicense anything. See [`NOTICE.md`](NOTICE.md).

_Last synced: 2026-12-20_
