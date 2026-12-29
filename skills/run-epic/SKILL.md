---
name: run-epic
description: Implement a whole AI Kickstart epic, in series or in parallel waves of stories (git worktrees), and close it with the epic Definition of Done. Use when the user says "implement epic E0N", "run-epic", "run the epic in parallel", "implementa la épica E0N" or similar in a repo with internal_docs/.
---

# Implement an epic

The methodology lives in `../../methodology/` relative to this skill's folder (the `ai-kickstart` plugin). Rules: `03-execution.md` (§3 waves, §4 gates, §7 security, §8 report); epic DoD in `02-templates.md`.

1. **Read** `CLAUDE.md`, `internal_docs/Epics/<E0N>/EPIC.md` (D#, A#, Q#) and its stories. Check which gates can run here (Docker, browser, network) and that the gitleaks hook is active. **What was deferred** (03 §2.4): `python3 ../../templates/scripts/epic-status.py --deferred` (path relative to this skill's folder, run from the repo root); show the user the items this epic touches, with a recommendation each, and wait for their answer.
2. **Series or parallel**: if not stated, ask. Recommend parallel only with at least 2 independent stories of size M or L.
3. **Wave plan** (if parallel): groups of stories with no dependencies between them, at most 3 per wave, at most one story with a migration per wave, the prototype never edited in parallel. Show it as a table (wave → stories → shared files) and **wait for approval**.
4. **For each story**: `run-story`. In parallel, one subagent per story in its own worktree and branch `story/E0N-US-NNN`, with a self-contained prompt (story, run-story rules, which shared files it may touch).
5. **After each wave**: merge branches one by one into the epic branch, resolve conflicts (migrations: regenerate if they clash), **wave-merge gates** (03 §4), `python3 scripts/epic-status.py --write` (EPIC and FEATURE tables are not resolved by hand in a conflict), wave report into the EPIC's `## Waves`, remove the worktrees. If a conflict changes another story's behaviour, stop and ask. When a feature's last story is done, its **feature gate** runs.
6. **Close**, in this order (details in the sections cited; don't restate them):
   1. Epic gates (`03-execution` §4).
   2. QA pass (§8): `python3 scripts/epic-status.py --summary E0N`. Tests named in reports that are not in the repo are blockers: fix them first. `qa-reviewer` in epic mode (its default small model, one round) only if the summary says so; otherwise the summary is the QA.
   3. Dependency audit and epic DoD checklist (`02-templates`).
   4. App design pass (`08-design.md` §After implementation): the epic's screens rendered from the app with the parity mocks at 390 and 1440 px, light and dark, `design-reviewer` in `app` mode; findings become stories or accepted `D#`.
   5. Light security review (§7). Pin check fails → the same prompt without the skill, and say so. Never the full audit.
   6. Final report (§8) with the proposed version and draft release notes (§10); before proposing the version, the same script with `--unclosed`, and tell the user what it lists.

Never push, tag or deploy: at the end, remind the user to run `check-sensitive` before pushing.
