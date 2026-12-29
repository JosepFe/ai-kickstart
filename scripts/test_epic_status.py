#!/usr/bin/env python3
"""Cases for templates/scripts/epic-status.py: python3 scripts/test_epic_status.py (no packages). Exit 1 on any failure."""
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "templates" / "scripts" / "epic-status.py"
TMP = Path(tempfile.mkdtemp(prefix="kick-test-"))


def write(path, text):
    p = TMP / "internal_docs" / "Epics" / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def story(status, report=""):
    return f'---\ntitle: "A story"\nstatus: {status}\n---\n# Story\n\n## Report\n\n{report}\n'


def run(*args):
    r = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=TMP, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


# E01: closed, with something deferred. Spanish headings.
write("E01-a/EPIC.md", "---\nstatus: done\n---\n## Decisiones\n| ID | Decisión | Porqué | Diferido | Aprobado por |\n|---|---|---|---|---|\n"
      "| D1 | Una ciudad | Basta | Ciudad por persona | Ana |\n| D2 | Sin nada | Basta | — | Ana |\n| D3 | Otra | Basta | Hecho en E02/US-001 | Ana |\n")
write("E01-a/US-001.md", story("done"))
write("E01-a/US-002.md", story("deferred"))
# E02: shipped work in an open epic, with a review pending.
write("E02-b/EPIC.md", "---\nstatus: in-progress\n---\n## Decisions\n| ID | Decision | Why | Deferred |\n|---|---|---|---|\n| D1 | One token | Enough | Many tokens |\n")
write("E02-b/US-001.md", story("done", "- `qa-reviewer`: pending, at epic close."))
write("E02-b/US-002.md", story("in-progress"))
# E03: not started. E00: never closed, nothing half done.
write("E03-c/EPIC.md", "---\nstatus: ready\n---\n")
write("E03-c/US-001.md", story("todo"))
write("E00-maintenance/EPIC.md", "---\nstatus: in-progress\n---\n")
write("E00-maintenance/US-001.md", story("done"))
write("E00-maintenance/US-002.md", story("todo"))

code, deferred = run("--deferred")
open_code, unclosed = run("--unclosed")
bad_code, _ = run("--no-such-option")
write("E02-b/US-001.md", story("done", "- Revisión `qa-reviewer`: hecha, sin bloqueos."))
write("E02-b/US-002.md", story("done"))
write("E02-b/EPIC.md", "---\nstatus: done\n---\n")
_, clean = run("--unclosed")

cases = [
    ("deferred: exit 0", code, 0),
    ("deferred: decision, Spanish heading", "E01-a D1: Ciudad por persona" in deferred, True),
    ("deferred: decision, English heading", "E02-b D1: Many tokens" in deferred, True),
    ("deferred: empty cell left out", "D2" in deferred, False),
    ("deferred: done later left out", "D3" in deferred, False),
    ("deferred: story", "E01-a US-002: A story" in deferred, True),
    ("unclosed: it warns, it does not fail", open_code, 0),
    ("unclosed: the epic", "E02-b" in unclosed, True),
    ("unclosed: the story not done", "US-002 in-progress" in unclosed, True),
    ("unclosed: the pending review", "US-001: - `qa-reviewer`: pending" in unclosed, True),
    ("unclosed: closed, not started and maintenance left out", any(e in unclosed for e in ("E01", "E03", "E00")), False),
    ("unclosed: nothing to say", clean.strip(), "ok: no shipped work in an epic that is still open"),
    ("unknown option is an error", bad_code != 0, True),
]
failed = [(n, got, want) for n, got, want in cases if got != want]
for n, got, want in failed:
    print(f"FAIL  {n}: got {got}, want {want}")
print(f"{len(cases) - len(failed)}/{len(cases)} passed")
sys.exit(1 if failed else 0)
