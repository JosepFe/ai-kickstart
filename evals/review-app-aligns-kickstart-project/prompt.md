---
name: review-app-aligns-kickstart-project
description: review-app in align mode measures an older Kickstart project, fixes docs and scaffold on a branch, removes the stale local agent copy keeping its project rule, and turns a never-written test into a bug story, without touching app code
tags: [review-app, align]
runs: 3
max_turns: 60
allowed_tools: [Read, Glob, Grep, Skill, Edit, Write, Bash]
---

Alinea este proyecto con AI Kickstart (review-app, modo align).
Rama nueva, sin push. Desviaciones registradas en CLAUDE.md o en un D#: se mantienen.
Lo que necesite código: historias en E00-maintenance o features propuestas.
Al final: informe en internal_docs/QA y lo que tengo que aprobar.
