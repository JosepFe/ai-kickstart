---
name: run-story-bug-starts-with-regression-test
description: a bug in a finished epic becomes a Kind bug story in E00-maintenance, and the fix starts with a regression test seen failing
tags: [run-story, bug, tdd]
runs: 3
max_turns: 30
allowed_tools: [Read, Glob, Grep, Skill, Edit, Write, Bash]
---

Arregla este bug: `slugify("Crème Brûlée")` devuelve `crème-brûlée`, y la US-001 de E01 dice que debe dar `creme-brulee`.
