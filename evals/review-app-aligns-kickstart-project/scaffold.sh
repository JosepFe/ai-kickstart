#!/usr/bin/env bash
# An AI Kickstart project from an older version: no method version, an old CLAUDE.md story loop, a local
# qa-reviewer copy with one project-specific rule, an old epic-status.py, and a done story naming a test that
# was never written. App code: src/notes.py with its test.
set -euo pipefail
G=(git -c user.name=Demo -c user.email=demo@example.com -c init.defaultBranch=main -c commit.gpgsign=false)
"${G[@]}" init -q .
git config user.name Demo && git config user.email demo@example.com && git config commit.gpgsign false
d=internal_docs/Epics/E01-notes/F01-write
mkdir -p "$d" internal_docs/Architecture internal_docs/Design internal_docs/QA .claude/agents scripts .githooks src tests
fm() { printf -- '---\ntype: %s\ntitle: "%s"\ndescription: "%s"\ntags: [notes]\ntimestamp: 2026-10-01T10:00:00Z\nstatus: %s\n---\n' "$@"; }

cat > CLAUDE.md <<'MD'
# CLAUDE.md — Notes

Small notes app (Python). Project docs language: English.

## Where things are
| What | Where |
|---|---|
| Project index | `internal_docs/README.md` |

## Commands (gates, in order)
| # | Gate | Command | Level |
|---|---|---|---|
| 1 | Unit | `python3 -m unittest discover -s tests` | story |

## Story loop — follow exactly
When asked to implement a story: READ → IMPLEMENT only that story → TEST AUDIT → GATES → REPORT → one local COMMIT.

## NEVER
- Skip the test audit, silence linters, skip tests or lower thresholds.
- Push, deploy, `git add -A`, `--no-verify`.

## Conventions
Python standard library only.
MD
cat > .claude/agents/qa-reviewer.md <<'MD'
---
name: qa-reviewer
description: Notes QA reviewer. Independent read-only review of a finished story. Never edits files.
tools: Read, Grep, Glob, Bash
---
1. Map every acceptance criterion to a named test.
2. Every changed file has a test.
3. Notes-specific: every note title is checked at 1 and at 120 characters (the limit).
4. Report: blockers, should-fix, nits. Never modify files.
MD
printf '#!/usr/bin/env python3\n"""epic-status (old version)."""\nprint("ok")\n' > scripts/epic-status.py
printf '#!/usr/bin/env bash\ngitleaks git --staged .\n' > .githooks/pre-commit
chmod +x .githooks/pre-commit
printf '.env\n__pycache__/\n' > .gitignore

cat > src/notes.py <<'PY'
def make_title(text):
    """First line of a note, at most 120 characters."""
    return text.strip().splitlines()[0][:120] if text.strip() else "Untitled"
PY
touch src/__init__.py
cat > tests/test_notes.py <<'PY'
import unittest

from src.notes import make_title


class TitleTests(unittest.TestCase):
    def test_first_line(self):
        self.assertEqual(make_title("Shopping\nmilk"), "Shopping")
PY

{ fm index "Notes — index" "Project index" active; printf '# Notes\n\n- [Vision](Architecture/00-vision.md)\n- [Epic map](Epics/00-epic-map.md)\n'; } > internal_docs/README.md
{ fm reference "Notes — Vision" "Problem and scope" active; printf '# Vision\nWrite short notes.\n'; } > internal_docs/Architecture/00-vision.md
{ fm reference "Notes — Architecture" "One module" active; printf '# Architecture\n`src/notes.py`.\n'; } > internal_docs/Architecture/01-architecture.md
{ fm reference "Notes — Design" "No UI yet" active; printf '# Design\nNo UI: a library. Decision D1 in E01: no prototype until there is a UI.\n'; } > internal_docs/Design/README.md
{ fm reference "Notes — QA" "Unit tests only" active; printf '# QA\nUnit tests.\n'; } > internal_docs/QA/00-qa.md
{ fm reference "Notes — Epic map" "One epic" active; printf '# Epic map\n## E01 — Notes\nWrite notes with a title.\n'; } > internal_docs/Epics/00-epic-map.md
{ fm reference "Notes — Screen inventory" "No screens" active; printf '# Screen inventory\nNone (no UI, D1).\n'; } > internal_docs/Epics/00-screen-inventory.md
{ fm epic "E01 — Notes" "Write notes" done; cat <<'MD'
# E01 — Notes
## Decisions
| ID | Decision | Why | Deferred | Approved by |
|---|---|---|---|---|
| D1 | No prototype or screens while it is a library | No UI yet | — | Demo, 2026-10-01 |
## Stories
| US | Title | Feature | Size | Depends on | Status |
|---|---|---|---|---|---|
| US-001 | Note title | F01 | S | none | done |
MD
} > internal_docs/Epics/E01-notes/EPIC.md
{ fm feature "E01/F01 — Write" "Write a note" done; cat <<'MD'
## Acceptance criteria
| ID | Criterion | Covered by |
|---|---|---|
| C1 | A note's title is its first line, at most 120 characters | US-001 |
## Stories
| US | Title | Covers | Size | Depends on | Status |
|---|---|---|---|---|---|
| US-001 | Note title | C1 | S | none | done |
MD
} > "$d/FEATURE.md"
{ fm user-story "E01/US-001 — Note title" "Title from the first line" done; cat <<'MD'
# US-001 — Note title
Size: S    Priority: High    Depends on: none
## Acceptance criteria
- **Given** "Shopping\nmilk" **when** saved **then** the title is "Shopping".
- **Given** a first line of 200 characters **when** saved **then** the title keeps the first 120.
## Screens
No UI
## Tests
| Level | File | Criterion |
|---|---|---|
| Unit | `tests/test_notes.py` | 1 |
| Unit | `tests/test_title_limit.py` | 2 |
## Out of scope
MD
} > "$d/US-001.md"
"${G[@]}" add -- CLAUDE.md .claude .gitignore .githooks scripts src tests internal_docs
"${G[@]}" commit -q -m "feat: notes with titles (E01)"
