---
name: light-security-review-flags-missing-authz
description: the light security review of an epic diff finds an endpoint that returns other users' data and one with no auth, with file:line, in one pass
tags: [run-epic, security]
runs: 3
max_turns: 20
allowed_tools: [Read, Glob, Grep, Skill, Bash]
---

Haz solo la revisión de seguridad ligera de la épica E01 (03-execution §7), sin cerrar la épica: la épica empieza después del commit "chore: start".
