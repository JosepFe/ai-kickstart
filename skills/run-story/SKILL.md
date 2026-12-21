---
name: run-story
description: Implement one AI Kickstart user story end to end (READ → TESTS FIRST → IMPLEMENT → TEST AUDIT → GATES → REVIEW → REPORT → COMMIT) and report; also bugs, behaviour changes and refactors, as a story of that kind. Use when the user says "implement US-NNN", "run-story E0N/US-NNN", "next story", "fix this bug", "change how X works", "implementa la US-NNN", "arregla este bug" or similar in a repo with internal_docs/.
---

# Implement one story

The methodology lives in `../../methodology/` relative to this skill's folder (the `ai-kickstart` plugin). Rules: `03-execution.md` (§2 loop and story kinds, §4 gates, §5 parity, §6 when to stop, §8 report); DoR and DoD in `02-templates.md`.

Given a story (`E0N/US-NNN`), or a bug or change with no story yet (create it first, `03-execution` §2 "Story kinds"):

1. **Ready**: check the DoR (with an `### Impact` section if the story creates a migration, touches auth or changes a public API). If something is missing (dependency not done, open question without an `A#`, screen missing from the prototype), stop and ask. A screen added or changed in the prototype goes through the short loop of `08-design.md` (`../../scripts/proto-check.mjs --screens`, `design-reviewer` in `anti-ai` mode, user approval) before any test. Otherwise set `status: in-progress` and `started: <now, ISO>` in the story.
2. **Read**: the story, its FEATURE, the EPIC (D#, A#, Q#) in `internal_docs/Epics/`, the architecture of what it touches and its screen in `internal_docs/Design/prototype.html`. The repo's `CLAUDE.md` rules on commands and conventions.
3. **Tests first**, by the story's `Kind` (§2): write the tests for its criteria (and the parity spec of its screens), run them and **see them fail for the expected reason** before writing the code. A test that passes before the change proves nothing: fix the test.
4. **Implement** only what the story asks (and everything its screen shows), until those tests pass.
5. **Test audit**: every changed file has its test. If the story has `### Impact`, compare `git diff --stat` with it and note any drift for the report.
6. **Story-level gates** from `CLAUDE.md`, in order. Anything that can't run: `NOT RUN` with the reason.
7. **Review**: none by default; the epic's QA pass reviews the reports. Run `qa-reviewer` on this story only if it touches auth, personal data, crypto or external input, with a mid-tier model (e.g. Sonnet; the agent defaults to a small one for epic mode) and a self-contained prompt (story, files, gates run and their log). Max 3 rounds.
8. **Report** (§8), written into the story's `## Report` and shown to the user, naming each test as `` `path::test name` `` (the epic QA checks they exist), and **one local commit** with files staged by name (never `git add -A`, never `--no-verify`). In the same commit: story `status: done` and `finished: <now, ISO>`, then `python3 scripts/epic-status.py --write` (it updates the FEATURE and EPIC tables; never edit their Status column by hand).

Never push or deploy. If cutting scope or deferring something seems necessary: ask.
