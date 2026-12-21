---
type: reference
title: "AI Kickstart — CLAUDE.md template"
description: "Template for the repo's CLAUDE.md, and where the agent, skills, hooks and scripts it relies on live"
tags: [ai-kickstart, claude-code, template, claude-md]
timestamp: 2026-12-04T00:00:00Z
status: active
---

# CLAUDE.md template

Fill in the `{{}}`. The loop below is a summary so the repo can be worked on without the plugin; the rules are in [03-execution](03-execution.md).

## CLAUDE.md

````markdown
# CLAUDE.md — {{Project}}

{{1-2 sentences: what it is and stack}}
Project docs language: {{English | Spanish}}.

## Where things are
| What | Where |
|---|---|
| Project index | `internal_docs/README.md` |
| Vision and architecture | `internal_docs/Architecture/` |
| Epic map, screen inventory, epics, features, stories | `internal_docs/Epics/` |
| New ideas not yet evaluated (end as epic, feature, story or discarded) | `internal_docs/Ideas/README.md` |
| Visual contract (prototype) and parity matrix | `internal_docs/Design/prototype.html`, `internal_docs/Design/README.md` |
| QA | `internal_docs/QA/` (security-audit summaries are kept outside the repo, in personal notes) |
| Methodology | AI Kickstart plugin (`ai-kickstart`, folder `methodology/`); `03-execution` is the playbook |

## Commands (gates, in order)
{{table: # · gate · command · level (story / feature / wave / epic) · must pass}}
Secrets: `.githooks/pre-commit` runs gitleaks on every commit.
Dependencies: `npm audit --audit-level=high`, `dotnet list package --vulnerable --include-transitive`.

## Story loop — follow exactly
When asked to implement a story, or to fix a bug or change behaviour (first write it as a story of
that `Kind`: bug / change / refactor; bugs in finished epics go to `Epics/E00-maintenance/`):
READY (DoR; `### Impact` if it touches a migration, auth or a public API) → READ (story, feature,
epic D#/A#/Q#, prototype screen) → TESTS FIRST (seen failing for the right reason; a bug starts with
a regression test, a refactor with green tests) → IMPLEMENT only that story until they pass →
TEST AUDIT (every changed file has a test; diff vs Impact) → GATES (story level) → REPORT (into the
story's `## Report`, tests named as `path::test name`) → one local COMMIT, files staged by name,
story `status`/`finished` set and `python3 scripts/epic-status.py --write` run in the same commit.
The story `status` is the source of truth: never edit the Status column of EPIC/FEATURE by hand.
A new idea (not a bug): add it to `internal_docs/Ideas/README.md` as `to evaluate` with its open
questions; no code until the user decides where it ends (`03-execution` §2.3).

## Parallel waves
When asked to run an epic in parallel: plan waves from the epic dependencies (no shared
migration in the same wave), show the plan, run each story in its own worktree and branch
`story/E0N-US-NNN` (max 3), merge one by one, run wave-merge gates.

## Backend conventions (Vertical Slice)
One slice per use case in `Features/<Feature>/<UseCase>/` (endpoint, request/response,
handler, validation) with its tests. No shared "services" layer unless two slices need it.

## NEVER
- Write the code before its test, skip the test audit, silence linters, skip tests or lower thresholds.
- Report a gate as passed without running it (use NOT RUN + reason).
- Change the UI without changing the prototype first (with approval and the short design loop, 08-design).
- Ignore a data-testid or skip a screen in the parity specs.
- Reduce scope or record a decision as approved by the user without explicit approval.
- Push, deploy, edit git identity, `git add -A` / `git add .`, `--no-verify`.
- Put secrets, real personal data, private domains or internal IPs in the repo (code, fixtures or internal_docs).

## Conventions
{{frontend · backend · tests}}
````

## What ships with the plugin

Not copied into the repo; one source each, so they cannot drift:

| What | Where in the plugin | Copied to the repo by `new-project` |
|---|---|---|
| `qa-reviewer` agent | `agents/qa-reviewer.md` | no |
| `run-story`, `run-epic`, `check-sensitive` skills | `skills/` | no |
| `git-guard` hook (blocks `--no-verify`, `git add -A`; asks before push and tag) | `hooks/` | no: active while the plugin is installed, only in repos with `internal_docs/` |
| gitleaks pre-commit hook | `templates/githooks/pre-commit` | yes, to `.githooks/pre-commit` (enable with `git config core.hooksPath .githooks`, with approval; false positives: `.gitleaksignore` with the fingerprint and the reason) |
| Status script | `templates/scripts/epic-status.py` | yes, to `scripts/` |
| Release workflow | `templates/workflows/release.yml` | yes, if the app is deployed |

To adapt the agent or a skill to one repo, write the project-specific rule in `CLAUDE.md` → `Conventions` (for example "parity at 393, 1024 and 1440 px"); they read it. Do **not** copy them into the repo's `.claude/`: a project copy with the same name wins over the plugin's when called by its short name, so the repo silently keeps an old version while the plugin moves on. `review-app` in align mode removes such copies ([07-upgrading](07-upgrading.md)).
