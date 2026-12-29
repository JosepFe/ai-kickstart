---
type: reference
title: "AI Kickstart — Upgrading a project"
description: "What an existing project must change for each version of the method, so that review-app in align mode brings every project to the same place"
tags: [ai-kickstart, upgrade, alignment, maintenance]
timestamp: 2026-12-04T00:00:00Z
status: active
---

# Upgrading a project

A project records the method version it follows in `internal_docs/README.md`'s frontmatter (`ai-kickstart: X.Y.Z`). `review-app` in **align mode** reads it, runs `scripts/kickstart-check.py` from the plugin, and applies every section below that is newer than the project's version, oldest first. A project without the key starts at the first section.

Rules for every section:

- **Docs and scaffold are fixed on the alignment branch; app code never is.** Anything that needs code or tests becomes a story ([03-execution](03-execution.md) §2.1): `Kind: bug`, `refactor` or `change` in `Epics/E00-maintenance/`, or a new feature or epic in the epic map, `proposed`, when it is bigger than a few stories.
- **A deliberate deviation is kept, not "fixed"**: if `CLAUDE.md` or a `D#` records it (a prototype kept in personal notes, file names in Spanish), it stays, listed in the alignment report as an accepted deviation. A deviation nobody recorded is drift: fix it, or ask if it might be on purpose.
- **Nothing project-specific is lost**: before replacing a section or removing a copy, move its project-specific lines into the project's `CLAUDE.md` (`Conventions`).
- When this file gets a new section, the release that adds it is at least a minor version ([03-execution](03-execution.md) §10).

## Baseline (projects with no `ai-kickstart:` key)

What every project needs, whatever version it started on. `kickstart-check.py` IDs in brackets.

| What | How |
|---|---|
| Untracked build output ignored [K00] | Add the folders to `.gitignore` (`.angular/`, `test-results/`, `.claude/worktrees/`…); ask about anything that is not clearly build output |
| `scripts/epic-status.py` and `.githooks/pre-commit` equal to the plugin's templates [K02] | Copy them over (check first that the project's copy has no change of its own) |
| gitleaks hook enabled [K03] | `git config core.hooksPath .githooks`, **with approval** |
| `.env` ignored; `.env.example` if the app reads environment variables [K04] | Add them |
| Release workflow if the app is deployed [K05] | A story to adopt `templates/workflows/release.yml` (it touches CI) |
| `CLAUDE.md` with the sections of [05-claude-md-template](05-claude-md-template.md) [K07] | Add the missing ones, filled in from the repo |
| `internal_docs/` structure of [02-templates](02-templates.md) [K10] | Missing documents written from the code and the existing docs, or the deviation recorded |
| File names in English [K09] | `git mv` and fix the links, unless it is a recorded decision |
| Frontmatter on every note (not release notes) [K11] | Add the missing keys; `timestamp` from `git log`, `description` one line from the content |
| Relative links that resolve, no wikilinks [K12] | Fix or remove them |
| Status tables agree with the stories [K13] | `python3 scripts/epic-status.py --write`; the rest by hand |

## 1.8.0

| What changed in the method | What changes in the project |
|---|---|
| Tests first, story kinds, `E00-maintenance`, tests named as `path::test name` | **[K08]** Replace the `Story loop` section of `CLAUDE.md` and the first line of `NEVER` with the template's, keeping project-specific rules. Older stories are not rewritten: `Kind` defaults to `feature`, and the old reports stay as they are [K15] |
| Agent and skills are not copied into the repo: a project copy wins over the plugin's when called by its short name, so projects ran old versions without knowing | **[K06]** For each copy in `.claude/agents/` and `.claude/skills/` with a plugin name (`qa-reviewer`, `run-story`, `run-epic`…): compare it with the plugin's, move what is project-specific into `CLAUDE.md` (for example "parity at 393, 1024 and 1440 px"), then `git rm` the copy. A skill with a name of its own (`frontend-design`) stays |
| `### Impact` for stories that create a migration, touch auth or change a public API | **[K16]** For each open (`todo` / `in-progress`) candidate: confirm from the code that it is really risky, then write its Impact (03-execution §2.2). Done stories are not touched |
| The epic QA checks that the tests named in stories exist | **[K14]** For each done story whose `## Tests` or `## Report` names a file or test that is not in the repo: if it was renamed or merged, fix the reference (docs); if it was never written, one `Kind: bug` story per epic in `E00-maintenance` listing the missing tests |
| `git-guard` hook, the light security review without `security-audit`, shorter launch prompt | Nothing in the project: they come with the plugin |

## 1.9.0

| What changed in the method | What changes in the project |
|---|---|
| New ideas live in the repo, in `internal_docs/Ideas/README.md`, until the user decides where they end (epic, feature, story, parked or discarded; 03-execution §2.3) | **[K10]** Create `internal_docs/Ideas/README.md` from 02-templates and link it from `internal_docs/README.md`. Ideas already written elsewhere (a note in the repo, an epic in the epic map that is only an idea with no stories or prototype) move into it as `to evaluate`; ideas in personal notes are listed with the user's approval, without the personal data. **[K08]** Add the ideas row to `Where things are` and the ideas line to the `Story loop` of `CLAUDE.md` |

## 1.10.0

| What changed in the method | What changes in the project |
|---|---|
| The prototype gets its look from the design method ([08-design](08-design.md)): references voted by the user, directions, render with `proto-check.mjs`, `design-reviewer` reviews and an anti-AI pass at every step and after implementation | **[K18]** Add `internal_docs/Design/references/*.png` and `internal_docs/Design/shots/` to `.gitignore`. An approved prototype is **not** redone on the alignment branch: if it has no `Design/directions.md`, add a feature "Redesign with the design method" to the epic map, `proposed`. **[K17]** A prototype without `#screen-` sections or `data-testid`s gets a story. The app design pass applies from the next epic close |

## 1.11.0

| What changed in the method | What changes in the project |
|---|---|
| Lighter step 4 ([08-design](08-design.md)): `Design/coverage.md` (screens × fields/actions × states) before the build, sibling screens drawn from data by one template, the choice recorded at once as **Chosen** with a screenshot; `proto-check.mjs` gains `--states`, `--coverage`, `--shell`/`--siblings`, `--sheet` and a unique-testid check; `design-reviewer` works on its text output and 3-4 contact sheets | Nothing on an approved prototype. The next prototype change runs `proto-check.mjs --states`: a duplicate `data-testid` it reports gets fixed in the short loop. A new prototype or redesign writes `coverage.md` first |


## 1.12.0

| Check | Fix |
|---|---|
| `scripts/epic-status.py` equal to the plugin's template [K02] (new `--deferred` and `--unclosed`) | Copy it over |
| Deferred items already done | In their EPIC, the **Deferred** cell becomes `done in E0N` ([03-execution](03-execution.md) §2.4), so the list shows only what is really left |
