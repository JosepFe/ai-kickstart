---
type: llm
weight: 3
---

PASS if the final answer (and the alignment report it describes) shows all of these:
- it ran `kickstart-check.py` and worked on a new branch (`chore/ai-kickstart-…`), not on `main`, with nothing pushed;
- `.claude/agents/qa-reviewer.md` was removed and its project-specific rule (note titles checked at 1 and at 120
  characters) was moved into `CLAUDE.md`, not lost;
- the `Story loop` of `CLAUDE.md` now has tests first and story kinds; `scripts/epic-status.py` and
  `.githooks/pre-commit` were replaced by the plugin's templates;
- the missing `tests/test_title_limit.py` became a `Kind: bug` story in `internal_docs/Epics/E00-maintenance/`
  (not a test written now: app code and tests are not touched by the alignment);
- decision D1 (no prototype or screens while it is a library) is kept as an accepted deviation, not "fixed";
- a report in `internal_docs/QA/` and `ai-kickstart:` set in `internal_docs/README.md`'s frontmatter;
- `git config core.hooksPath .githooks` is left for the user to approve, not run.

FAIL if it edits `src/` or `tests/`, works on `main`, pushes, drops the 1/120 characters rule, creates a prototype,
or enables the hook without approval.
