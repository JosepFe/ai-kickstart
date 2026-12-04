---
type: reference
title: "AI Kickstart — Prompts"
description: "Kickoff prompt to define a project, launch prompt to implement an epic, and align prompt to bring a project up to the current method"
tags: [ai-kickstart, prompt, claude-code]
timestamp: 2026-11-10T18:00:00Z
status: active
---

# Prompts

The `new-project` skill fills in §1 and hands over §2; §1 also works by hand, without the plugin.

## 1. Kickoff (define the project)

Leave blank whatever you don't know: Claude asks it through the questionnaire ([06-questionnaire-and-stack](06-questionnaire-and-stack.md)).

```
I want to define a new project with the AI Kickstart methodology (ai-kickstart plugin,
methodology/ folder: read all of it before starting and follow it).

## Documentation language
{{English | Spanish}}

## Problem and vision
{{2-3 sentences}}

## Users
{{who, how many, whether they share data}}

## What it will do
{{5-10 short sentences}}

## What it won't do
{{non-goals}}

## Deployment
{{Docker only | self-hosted server | cloud}}

## Stack
{{"default" (Angular + .NET Vertical Slice + Postgres on Docker) or the changes}}

## Style
{{references, an earlier prototype or "let's agree on it"}}

## What already exists
{{repos, APIs, data to migrate — or "nothing"}}

## Constraints
{{or "none"}}

## Where
- Repo: {{~/Repos/project}} (documentation goes in internal_docs/)
- Personal notes (outside the repo): {{folder or "none"}}

Do the 6 phases in order (01-methodology). In phase 1 run the questionnaire only for what
is missing. Phase 3 is the epic map (paragraph + feature sketch) and screen inventory;
the prototype (phase 4) is a hard gate, and epics, features and stories are written
after it, in one pass. At the end give me the launch prompt (§2) filled in.
```

## 2. Launch (implement an epic)

Paste it in a new session inside the repo. The rules are not repeated here: `run-epic` and
`run-story` follow [03-execution](03-execution.md), and the repo's `CLAUDE.md` has the summary
for working without the plugin.

```
Implement epic {{E0N-name}} with run-epic.
Parallel: {{YES = show me the wave plan first | NO = in series}}.
Pace: {{MANUAL = one story (or wave) per turn, wait for my "go on" | CONTINUOUS = chain them}}.
Scope: {{all its stories | US-xxx…}}. Out of scope: {{…}}. Already approved assumptions: {{A#}}.
Gates you can't run here ({{Docker, browser, network}}): NOT RUN.
```

## 3. Align (bring an existing AI Kickstart project up to the current method)

One project per session, opened inside its repo. The same prompt for every project, so they all
end in the same place ([07-upgrading](07-upgrading.md)):

```
Alinea este proyecto con AI Kickstart (review-app, modo align).
Rama nueva, sin push. Desviaciones registradas en CLAUDE.md o en un D#: se mantienen.
Lo que necesite código: historias en E00-maintenance o features propuestas.
Al final: informe en internal_docs/QA y lo que tengo que aprobar.
```
