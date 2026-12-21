---
type: reference
title: "AI Kickstart — Templates"
description: "internal_docs structure in the repo and personal notes outside it, templates for the epic map, EPIC.md, FEATURE.md, US-NNN.md and screen inventory, story and epic Definition of Ready/Done, and slicing rules (SPIDR, INVEST)"
tags: [ai-kickstart, template, epic, user-story, dor, dod]
timestamp: 2026-11-10T18:00:00Z
status: active
---

# Templates

Headings below are in English; in a Spanish project, translate them (the structure stays the same).

## Structure

### In the repo (everything needed to work from any machine)

```
<repo>/
  CLAUDE.md
  .claude/                               (only repo-specific additions: the agent and skills come with the plugin)
  .githooks/pre-commit                   (gitleaks)
  scripts/epic-status.py                 (story status → EPIC/FEATURE tables, QA summary)
  internal_docs/
    README.md                            index: links, epic table, roadmap, open questions
    Architecture/  00-vision.md  01-architecture.md
    Design/        prototype.html  README.md (tokens, parity matrix)
                   references/  directions.md  directions/  reviews/   (design method, 08-design; screenshots not committed)
    Epics/         00-epic-map.md  00-screen-inventory.md
                   E01-<name>/EPIC.md
                   E01-<name>/F01-<name>/FEATURE.md  US-001.md ...
                   E00-maintenance/EPIC.md  US-001.md ...   (bugs and changes after an epic is done; created when first needed)
    Ideas/         README.md                (ideas to evaluate: they end as epic, feature, story or discarded)
    QA/            00-qa.md
```

- **Relative markdown links** (`[EPIC](../E01-x/EPIC.md)`), no wikilinks: they work on GitHub, in the editor and in Obsidian (opening `internal_docs/` as a vault).
- Git keeps the history: no `_archive-v1/` folders in the repo.
- Story numbering is **continuous per epic** (`E03/US-004`), not per feature.
- Documents in the language chosen at kickoff (English or Spanish, questionnaire question 0); file names, endpoints, code and `CLAUDE.md` in English. Status values (`todo`, `in-progress`…) stay in English.

### Status: one source of truth

The `status` in each `US-NNN.md` frontmatter is the only one written by hand (by `run-story`). The Status column of the EPIC and FEATURE tables and the `status` of each FEATURE and EPIC follow from it: `python3 scripts/epic-status.py --write` updates them, and without arguments it only checks (exit 1 on any mismatch). A feature or epic is `done` when all its stories are `done` (or `deferred` with approval), `in-progress` as soon as one starts. An external tracker (Azure DevOps, Jira, GitHub Issues), if there is one, mirrors this status; it never leads.

### Personal notes (what does not go into the repo)

In your own notes system (Obsidian, Notion, a folder…), outside the repo:

```
<Project>/
  Index          what it is, link to the repo and to internal_docs/README.md, one-line status
  To-do          where the work was left
  Notes/         personal notes, private context (servers, accounts, people); ideas for the app go to internal_docs/Ideas/
  Security/      security-audit-prompt.md (the full audit, ready to paste: templates/security-audit-prompt.md)
                 YYYY-MM-DD-security-audit.md (summaries of each full audit: they list open weaknesses)
```

Rule: if something should not be visible on GitHub even in a private repo, it goes into personal notes; if it is needed to implement, it goes into the repo **without the sensitive value** (e.g. "the public domain, in the `PUBLIC_URL` variable").

## Ideas/README.md

Ideas for the app before anyone decides what they are ([03-execution](03-execution.md) §2.3). A row per idea is never deleted: when it is decided, the row says where it went.

```markdown
---
type: reference
title: "<Project> — Ideas to evaluate"
description: "New ideas that are not yet an epic, feature or story: what they are, open questions and where they ended"
tags: [<project>, ideas, backlog]
timestamp: <ISO>
status: active
---
# Ideas to evaluate

Each idea is evaluated with <user> and ends as one of:
- a new **epic** (`Epics/E0N-*/EPIC.md`, with its row in the [epic map](../Epics/00-epic-map.md));
- a **feature** of an existing epic;
- a single **story** (bugs and small fixes in [E00 — Maintenance](../Epics/E00-maintenance/EPIC.md));
- **discarded**, with the reason.

While it is here it has no epic number and no prototype. Personal data that comes up while discussing it goes to personal notes, never here.

| Idea | Date | Status | Ended in |
|---|---|---|---|
| [<short name>](#<anchor>) | <YYYY-MM-DD> | to evaluate: <what is missing> | — |

## <short name>
<What it is and why, in the user's words; who proposed it.>

Open questions to evaluate it (before the prototype, which rules the UI):
- <question>

Likely fit: <epic of its own / feature of E0N / story>, decided when the questions are answered.
```

Status values: `to evaluate` (with what is missing) · `accepted` → **Ended in** links the epic, feature or story · `discarded` (reason in its section) · `parked` (worth it, not now; why). Accepting one creates its epic as `draft` (or its story as `todo`) in the same commit that updates the row.

## Epic map (phase 3)

```markdown
---
type: reference
title: "<Project> — Epic map"
description: "<n> epics, their order and dependencies"
tags: [<project>, epics, roadmap]
timestamp: <ISO>
status: draft
---
# Epic map

## E01 — <name>
<Paragraph: problem it solves, value and what is in. 3-5 sentences.>

| Feature | What it does (one line) | Screens |
|---|---|---|
| F01 — <name> | … | `screen-…`, `screen-…` · or No UI |

## E02 — …

## Order and dependencies
| Epic | Depends on | Phase |
(ASCII roadmap)
```

In phase 5 the map is completed with the number of stories per epic.

## EPIC.md (phase 5)

```markdown
---
type: epic
title: "E0N — <name>"
description: "<one line>"
tags: [<project>, epic, e0n]
timestamp: <ISO>
status: draft | ready | in-progress | done
---
# E0N — <name>

## Problem and value
## Epic acceptance criteria   (observable, 3-6)
## Decisions
| ID | Decision | Why | Deferred | Approved by |
## Assumptions      | ID | Assumption | If it does not hold |
## Risks            | ID | Risk | Mitigation |
## Open questions   | ID | Question | Owner | Assumption meanwhile |
## Stories          | US | Title | Feature | Size | Depends on | Status |   (Status: epic-status.py)
## Dependencies     (ASCII: US-001 ──▶ US-003 ──▶ US-005)
## Waves            (parallel only: one `### Wave N` per wave, with its report, 03-execution §8)
```

A decision the user has not stated stays **`proposed`**: never "approved by the user" on their behalf.

## FEATURE.md

```markdown
---
type: feature
title: "E0N/F01 — <name>"
description: "<one line>"
tags: [<project>, feature, e0n]
timestamp: <ISO>
status: draft | ready | in-progress | done
---
# E0N/F01 — <name>

## Capability
<What the user can do once it works, 1-3 sentences. Quote the prototype screen.>

## Acceptance criteria   (observable, 3-6, each with an ID)
| ID | Criterion (what the user sees or the system returns) | Covered by |
|---|---|---|
| C1 | … | US-001, US-002 |

## Non-functional requirements   (measurable: a number, a limit or a check; or `none`)
| Area | Requirement | Check |
|---|---|---|
| Performance | … | gate `<command>` |
| Security | … | … |
| Accessibility | … on `#screen-…` | … |

## Stories
| US | Title | Covers | Size | Depends on | Status |   (Status: epic-status.py)
```

Every criterion is covered by at least one story's acceptance criteria, and each non-functional requirement has a check. A criterion without a story is a blocker, not a note.

## US-NNN.md

```markdown
---
type: user-story
title: "E0N/US-NNN — <title>"
description: "<one line>"
tags: [<project>, user-story, e0n]
timestamp: <ISO>
status: todo | in-progress | done | deferred
started: <ISO, when run-story starts it>
finished: <ISO, when its gates are green>
---
# US-NNN — <title>

Size: S | M | L    Priority: High | Medium | Low    Depends on: US-xxx | none    Kind: feature | bug | change | refactor

## Value
**As** <persona> **I want** <action> **so that** <benefit>.

## Acceptance criteria
- **Given** … **when** … **then** …   (3-5, each with its test)

## Screens
`#screen-<id>` (+ states) — or `No UI`. Criteria quote the prototype's copy and data.

## Technical notes
Hints, not orders: slice/endpoints, tables, components, links to architecture.
Shared files it touches (migrations, routes, service registration): matters for parallel work.

### Impact   (required if it creates or changes a migration, touches auth or changes a public API; 03-execution §2.2)
- Code: entry points, callers and consumers (found with grep).
- Data: tables, columns, existing rows; can the migration be rolled back, and how.
- Compatibility: what keeps working during the deploy.
- Rollback: command or steps; what is irreversible.

## Tests
| Level | File | Criterion |

## Out of scope

## Report   (written by run-story when it closes the story, 03-execution §8; tests named as `path::test name`)
```

Sizes: **S** 15-30 min · **M** 30-60 min · **L** 1-2 h. Bigger, or more than 5 criteria: slice it before planning.

`Kind` defaults to `feature` when missing. A `bug` story's criteria are the expected behaviour, and its first criterion carries the steps to reproduce (03-execution §2.1). Bugs and changes in features whose epic is already done go to `Epics/E00-maintenance/` (an epic that is never closed).

## Screen inventory

| screen-id | Feature | States | Data shown | Stories |
|---|---|---|---|---|

## Slicing (SPIDR)

**S**pike (unknown → time-box) · **P**aths (paths with their own value) · **I**nterfaces (API and UI separately) · **D**ata (fewer fields first) · **R**ules (one rule at a time). Vertical first; foundations (workspace, E2E, parity, deployment) are stories of their own.

## Definition of Ready (story)

1. Value, 3-5 criteria, notes, tests and out of scope written.
2. Size S/M/L; dependencies done or mockable.
3. Open questions answered or covered by an `A#`.
4. With UI: screens exist in the prototype, with their row in the parity matrix and planned `data-testid`s.
5. If it creates or changes a migration, touches auth or changes a public API: `### Impact` written.

## Definition of Done (story)

1. Every criterion proven by a named test (`path::test name` in the report) that was **seen failing before the code** (for a `bug`, the regression test reproduced it; for a `refactor`, the tests were green before and after).
2. Applicable gates green; those that could not run, `NOT RUN` with the reason.
3. With UI: its screen's parity test passes.
4. Touched docs (`internal_docs/`) updated **in the same commit**: story `status`, `finished` and `## Report` written, then `scripts/epic-status.py --write`.
5. Local commit with the gitleaks hook green.
6. Report delivered ([03-execution](03-execution.md) §8), the same one written in the story.

## Definition of Done (epic)

1. Every story `done`, or `deferred` with explicit approval; `scripts/epic-status.py` passes (no mismatch).
2. **Full gates** green after integrating the last wave (unit, integration, build, E2E, parity of every screen in the epic, docker build); `NOT RUN` with reason.
3. **Dependencies** with no high or critical vulnerabilities (`npm audit`, `dotnet list package --vulnerable --include-transitive`), or accepted in writing as a `D#`.
4. **Migrations** reviewed: they apply from scratch and over the previous version; with real data, the rollback in each story's `### Impact` is tested or its irreversible effects accepted as a `D#`.
5. **`check-sensitive`** clean before the push.
6. **Light security review** of the epic's diff done ([03-execution](03-execution.md) §7) and no open critical or high findings (fixed by a story, or accepted as a `D#` in the EPIC). The full `security-audit` is not part of the DoD: the user runs it by hand when they decide.
7. **Operations** (if deployed): environment variables in `.env.example` and in the architecture, healthcheck, database backups and, on a self-hosted server, its setup there (proxy, domains, backups, monitoring).
8. Docs up to date: `internal_docs/README.md`, epic map, EPIC and the epic's final report.
9. **Release** (if deployed): proposed version with its reason and draft notes ([03-execution](03-execution.md) §10); a major or `1.0.0` approved as a `D#`; the tag `vX.Y.Z` is created only with the order to deploy.
10. **App design pass** on the epic's screens ([08-design](08-design.md) §After implementation): anti-AI verdict `no` or `slight`, its findings fixed by a story or accepted as a `D#`.
