#!/usr/bin/env bash
# A finished epic E01 whose slugify() keeps accents, against its own criterion. Python standard library only.
set -euo pipefail
G=(git -c user.name=Demo -c user.email=demo@example.com -c init.defaultBranch=main -c commit.gpgsign=false)
"${G[@]}" init -q .
git config user.name Demo && git config user.email demo@example.com && git config commit.gpgsign false
d=internal_docs/Epics/E01-recipes/F01-urls
mkdir -p "$d" app tests
cat > CLAUDE.md <<'MD'
# Demo
Recipes app. Methodology: AI Kickstart plugin (03-execution is the playbook).
## Commands (gates, in order)
| # | Gate | Command | Level |
|---|---|---|---|
| 1 | Unit | `python3 -m unittest discover -s tests -v` | story |
MD
cat > app/slug.py <<'PY'
import re


def slugify(title):
    """URL slug for a recipe title."""
    return re.sub(r"[^\w]+", "-", title.lower()).strip("-")
PY
touch app/__init__.py
cat > tests/test_slug.py <<'PY'
import unittest

from app.slug import slugify


class SlugTests(unittest.TestCase):
    def test_spaces_become_dashes(self):
        self.assertEqual(slugify("Apple pie"), "apple-pie")
PY
cat > internal_docs/Epics/E01-recipes/EPIC.md <<'MD'
---
type: epic
title: "E01 — Recipes"
status: done
---
# E01 — Recipes
## Stories
| US | Title | Feature | Size | Depends on | Status |
|---|---|---|---|---|---|
| US-001 | Readable recipe URLs | F01 | S | none | done |
MD
cat > "$d/FEATURE.md" <<'MD'
---
type: feature
title: "E01/F01 — URLs"
status: done
---
## Acceptance criteria
| ID | Criterion | Covered by |
|---|---|---|
| C1 | A recipe URL is its title in lowercase ASCII, words joined by dashes | US-001 |
## Stories
| US | Title | Covers | Size | Depends on | Status |
|---|---|---|---|---|---|
| US-001 | Readable recipe URLs | C1 | S | none | done |
MD
cat > "$d/US-001.md" <<'MD'
---
type: user-story
title: "E01/US-001 — Readable recipe URLs"
status: done
---
# US-001 — Readable recipe URLs
Size: S    Priority: High    Depends on: none    Kind: feature
## Acceptance criteria
- **Given** the title "Apple pie" **when** its URL is built **then** the slug is `apple-pie`.
- **Given** the title "Crème Brûlée" **when** its URL is built **then** the slug is `creme-brulee` (accents removed, ASCII only).
## Screens
No UI
## Tests
| Level | File | Criterion |
|---|---|---|
| Unit | `tests/test_slug.py` | 1, 2 |
## Report
- C1 → `tests/test_slug.py::test_spaces_become_dashes`
MD
"${G[@]}" add CLAUDE.md app tests internal_docs && "${G[@]}" commit -q -m "feat: readable recipe URLs"
