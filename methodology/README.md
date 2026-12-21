---
type: index
title: "AI Kickstart"
description: "Methodology to define and build projects with Claude Code: questionnaire and default stack, prototype as contract, stories bound to the prototype, docs in the repo (internal_docs), story-by-story or parallel-wave execution and security before deploying"
tags: [ai-kickstart, methodology, template, claude-code]
timestamp: 2026-11-10T18:00:00Z
status: active
---

# AI Kickstart — Methodology

| What it does | How it stays light |
|---|---|
| HTML prototype as the **visual contract** (before the stories) | Architecture: 2 docs |
| EPIC with decisions D#, assumptions A#, risks R#, questions Q# | QA: 1 doc |
| Epics, features and stories written **once**, after the prototype | Before the prototype, only a map (paragraph + feature sketch) and the screen inventory |
| One story per file, Given/When/Then, bound to its `#screen-` | Parity: E2E on **structure and copy** (no pixels) |
| Short DoR / DoD (story and epic), SPIDR for slicing | Consistency: a short checklist |
| 1 story = 1 iteration = 1 local commit, tests seen failing before the code, honest gates (`NOT RUN`); bugs and changes are stories too | Agents: `qa-reviewer` and, when it pays off, parallel implementers in waves |
| Project docs **in the repo** (`internal_docs/`) | Anything personal or sensitive stays outside the repo |
| Security: gitleaks on every commit, `check-sensitive` before pushing, a light `security-audit` review per epic, the full audit by hand | Default stack: Angular + .NET (Vertical Slice) + Postgres on Docker |
| Stop and ask before cutting scope | No separate ADRs: they live in the decisions table |

## Flow

1. **Define**: `new-project` skill (or the prompt in [04-prompts](04-prompts.md) §1). Claude runs the 6 phases of [01-methodology](01-methodology.md): discovery with questionnaire → architecture → epic map and screen inventory → **prototype** (design method in [08-design](08-design.md)) → epics, features and stories → QA, scaffold and index.
2. **Build**: `run-story` (one story) or `run-epic` (one epic, in series or in parallel waves), or the prompt in [04-prompts](04-prompts.md) §2. Rules in [03-execution](03-execution.md).
3. **Push**: `check-sensitive` before every push.
4. **Deploy**: epic DoD ([02-templates](02-templates.md)), with the light security review. The full `security-audit` when you decide, from the prompt in your notes.

For an existing app: `review-app` skill (adopt). To bring an AI Kickstart project up to the current method after a plugin update: `review-app` in align mode, one project per session, with the prompt in [04-prompts](04-prompts.md) §3.

## Notes

| Note | Content |
|---|---|
| [01-methodology](01-methodology.md) | The 6 phases, what each produces and its check |
| [02-templates](02-templates.md) | Repo / personal-notes structure, epic map, EPIC.md, FEATURE.md, US-NNN.md, inventory, story and epic DoR/DoD, SPIDR |
| [03-execution](03-execution.md) | Story loop with tests first, story kinds (feature, bug, change, refactor) and impact, parallel waves, four-level gates, medium parity, security, when to stop, report, git |
| [04-prompts](04-prompts.md) | Kickoff prompt and epic launch prompt |
| [05-claude-md-template](05-claude-md-template.md) | Repo CLAUDE.md, and where the agent, skills, hooks and scripts live |
| [08-design](08-design.md) | Design method for the prototype: context, references voted by the user, directions, render and reviews, anti-AI pass at every step and after implementation |
| [07-upgrading](07-upgrading.md) | What an existing project changes for each method version; `review-app` align mode applies it |
| [06-questionnaire-and-stack](06-questionnaire-and-stack.md) | Phase 1 questions and default stack |
