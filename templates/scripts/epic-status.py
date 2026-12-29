#!/usr/bin/env python3
"""Story status is the source of truth; EPIC.md and FEATURE.md tables follow it.

Usage (from the repo root):
  python3 scripts/epic-status.py                 check every epic, exit 1 on any mismatch
  python3 scripts/epic-status.py --write         fix the Status columns and feature/epic status
  python3 scripts/epic-status.py --summary E01   mechanical part of the epic QA pass (markdown),
                                                 including tests named in reports that are not in the repo
  python3 scripts/epic-status.py --deferred      what every epic left for later (decisions and stories)
  python3 scripts/epic-status.py --unclosed      before a release: shipped work in epics still open, pending reviews

Only the standard library. Works on English or Spanish headings.
"""
import re
import subprocess
import sys
from pathlib import Path

EPICS = Path("internal_docs/Epics")
STORY_ID = re.compile(r"US-\d+")
STATUS_COLS = {"status", "estado"}
NONE_VALUES = {"", "none", "ninguno", "ninguna", "-", "—"}
DEFERRED_COLS = {"deferred", "diferido", "aplazado"}
DONE_LATER = re.compile(r"(done|hecho|hecha) (in|en) E\d+", re.I)
PENDING_REVIEW = re.compile(r"(?=.*(review|revisi[oó]n|audit))(?=.*\b(pending|pendiente)\b)", re.I)
FLAG = re.compile(r"NOT RUN|NOT VERIFIED")
STORY_STATUSES = {"todo", "in-progress", "done", "deferred"}
# Story sections whose tests must exist once it is done: the planned tests table and the report
TEST_SECTIONS = re.compile(r"^##\s+(Tests|Pruebas|Report|Informe)\b.*$", re.M | re.I)
# A test named there: `path/to/file.spec.ts` or `path/to/file::test name`
TEST_REF = re.compile(r"`([\w@./-]+\.(?:ts|tsx|js|jsx|mjs|cjs|py|cs|fs|go|rs|java|kt|swift|rb|php|sh|dart|vue|svelte))(?:::([^`]+))?`")
TESTISH = re.compile(r"^[^.].*(test|spec)", re.I)


def front(text):
    """Frontmatter as a dict (flat `key: value` lines only)."""
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}
    out = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip().strip('"')
    return out


def set_front(text, key, value):
    return re.sub(rf"^({key}:).*$", rf"\g<1> {value}", text, count=1, flags=re.M)


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def tables(lines):
    """Yield (header_index, header_cells, [row_indexes]) for every markdown table."""
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            head, rows, j = cells(lines[i]), [], i + 2
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                rows.append(j)
                j += 1
            yield i, head, rows
            i = j
        else:
            i += 1


def story_tables(lines):
    for h, head, rows in tables(lines):
        low = [c.lower() for c in head]
        if low and low[0] == "us" and STATUS_COLS & set(low):
            col = next(k for k, c in enumerate(low) if c in STATUS_COLS)
            yield col, rows


def first_word(cell):
    """`done (`fa8dbab`)` -> `done`: a table may add the commit after the status."""
    m = re.match(r"[a-z-]+", cell.strip().lower())
    return m.group() if m else cell.strip()


def derive(statuses, current):
    """Feature/epic status from its stories; None = leave it as it is (also with unknown story statuses)."""
    if not statuses or any(s not in STORY_STATUSES for s in statuses):
        return None
    if all(s in ("done", "deferred") for s in statuses) and "done" in statuses:
        return "done"
    if any(s in ("in-progress", "done") for s in statuses):
        return "in-progress"
    return None if current in ("draft", "ready") else "ready"


def load(epic_dir):
    stories = {}
    for f in sorted(epic_dir.glob("**/US-*.md")):
        sid = STORY_ID.search(f.name).group()
        text = f.read_text(encoding="utf-8")
        stories[sid] = {"path": f, "text": text, "fm": front(text), "feature": f.parent}
    return stories


def sync_doc(path, stories, statuses, write, problems):
    """Check (and fix) one EPIC.md or FEATURE.md against its stories."""
    text = path.read_text(encoding="utf-8")
    lines = text.split("\n")
    seen, has_status_table = set(), False
    for col, rows in story_tables(lines):
        has_status_table = True
        for r in rows:
            row = cells(lines[r])
            m = STORY_ID.search(row[0]) if row else None
            if not m:
                continue
            sid = m.group()
            seen.add(sid)
            if sid not in stories:
                problems.append((False, f"{path}: {sid} is in the table but has no file"))
                continue
            want = stories[sid]["fm"].get("status", "")
            if want not in STORY_STATUSES:
                continue  # reported once per story by check()
            if col < len(row) and first_word(row[col]) != want:
                problems.append((True, f"{path}: {sid} table says '{row[col]}', story says '{want}'"))
                row[col] = want
                lines[r] = "| " + " | ".join(row) + " |"
    # A table without a Status column (older templates) has nothing to keep in sync.
    for sid in sorted(set(statuses) - seen) if has_status_table else []:
        problems.append((False, f"{path}: {sid} has a file but no row in the table"))
    current = front(text).get("status", "")
    want = derive(list(statuses.values()), current)
    if want and want != current:
        problems.append((True, f"{path}: status '{current}', its stories say '{want}'"))
    if write:
        new = "\n".join(lines)
        if want and want != current:
            new = set_front(new, "status", want)
        if new != text:
            path.write_text(new, encoding="utf-8")


def check(write):
    problems = []
    for epic_dir in sorted(p for p in EPICS.glob("E*") if p.is_dir()):
        stories = load(epic_dir)
        for sid, v in stories.items():
            st = v["fm"].get("status", "")
            if st not in STORY_STATUSES:
                old = v["fm"].get("state")
                hint = f" (old format: `state: {old}` holds the story status; move it to `status:`)" if old else ""
                problems.append((False, f"{v['path']}: status '{st}' is not one of {'|'.join(sorted(STORY_STATUSES))}{hint}"))
        for feature in sorted(epic_dir.glob("F*/FEATURE.md")):
            own = {s: v["fm"].get("status", "") for s, v in stories.items() if v["feature"] == feature.parent}
            sync_doc(feature, stories, own, write, problems)
        if (epic_dir / "EPIC.md").exists():
            sync_doc(epic_dir / "EPIC.md", stories, {s: v["fm"].get("status", "") for s, v in stories.items()}, write, problems)
    for fixable, p in problems:
        print(("fixed: " if write and fixable else "fix by hand: " if write else "") + p)
    if not problems:
        print("ok: story status, tables and feature/epic status agree")
    left = [p for fixable, p in problems if not (write and fixable)]
    return 1 if left else 0


def last_commit(path):
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%h", "--", str(path)], capture_output=True, text=True)
        return out.stdout.strip() or "uncommitted"
    except OSError:
        return "?"


def section_rows(lines, first_cells):
    """Rows of tables whose first header cell is one of first_cells."""
    for h, head, rows in tables(lines):
        if head and head[0].lower() in first_cells:
            yield [cells(lines[r]) for r in rows]


def test_sections(text):
    """(tests table text, report text) of a story; Spanish headings too."""
    out = {"tests": [], "report": []}
    for m in TEST_SECTIONS.finditer(text):
        rest = text[m.end():]
        nxt = re.search(r"^##\s", rest, re.M)
        kind = "tests" if m.group(1).lower() in ("tests", "pruebas") else "report"
        out[kind].append(rest[: nxt.start()] if nxt else rest)
    return "\n".join(out["tests"]), "\n".join(out["report"])


def repo_files():
    try:
        out = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"], capture_output=True, text=True)
        if out.returncode == 0:
            return out.stdout.splitlines()
    except OSError:
        pass
    return [str(p) for p in Path(".").rglob("*") if p.is_file() and ".git" not in p.parts]


def resolve(path, files):
    """Files the reference may mean: the exact path, or one ending in it (`test_x.py`, `tests/X.cs` under `backend/`)."""
    if Path(path).is_file():
        return [Path(path)]
    return [Path(f) for f in files if f.endswith("/" + path.lstrip("./"))]


def test_refs(stories):
    """Tests named in the Tests table or the report of done stories that are not in the repo (03-execution §8)."""
    lines, found, files = [], 0, repo_files()
    for sid, v in stories.items():
        if v["fm"].get("status") != "done":
            continue
        planned, report = test_sections(v["text"])
        # every file in the Tests table is a test (scripts too); in the report, only what looks like one
        refs = [(p, n) for p, n in TEST_REF.findall(planned) if not Path(p).name.startswith(".")]
        refs += [(p, n) for p, n in TEST_REF.findall(report) if n or TESTISH.search(Path(p).name)]
        if not refs:
            lines.append(f"- **{sid} names no test** in `## Tests` or `## Report` (expected `` `path::test name` ``)")
        for path, name in dict.fromkeys(refs):
            candidates = resolve(path, files)
            if not candidates:
                lines.append(f"- **{sid}: `{path}` not found**")
            elif name and not any(name.strip().strip("'\"") in f.read_text(encoding="utf-8", errors="replace") for f in candidates):
                lines.append(f"- **{sid}: `{name.strip()}` not found in `{path}`**")
            else:
                found += 1
    return lines, found


def summary(epic_id):
    matches = [p for p in EPICS.glob(f"{epic_id}*") if p.is_dir()]
    if not matches:
        print(f"no epic folder {EPICS}/{epic_id}*")
        return 1
    epic_dir = matches[0]
    stories = load(epic_dir)
    epic_text = (epic_dir / "EPIC.md").read_text(encoding="utf-8")
    out, reasons = [f"# QA summary — {epic_dir.name}", ""], []

    waves = len(re.findall(r"^###\s+(Wave|Oleada)\b", epic_text, re.M | re.I))
    if waves > 1:
        reasons.append(f"{waves} waves")

    for feature in sorted(epic_dir.glob("F*/FEATURE.md")):
        lines = feature.read_text(encoding="utf-8").split("\n")
        own = {s: v for s, v in stories.items() if v["feature"] == feature.parent}
        out += [f"## {feature.parent.name}", "", "| US | Status | Started | Finished | Commit | Flags |", "|---|---|---|---|---|---|"]
        for sid, v in own.items():
            flags = sum(1 for l in v["text"].splitlines() if FLAG.search(l))
            out.append(f"| {sid} | {v['fm'].get('status', '?')} | {v['fm'].get('started', '')} | {v['fm'].get('finished', '')} | {last_commit(v['path'])} | {flags or ''} |")
        out.append("")
        for rows in section_rows(lines, {"id"}):
            for row in rows:
                if not re.match(r"C\d+", row[0]) or len(row) < 3:
                    continue
                cover = STORY_ID.findall(row[-1])
                undone = [s for s in cover if stories.get(s, {}).get("fm", {}).get("status") != "done"]
                if not cover:
                    out.append(f"- **{row[0]} has no story**")
                elif undone:
                    out.append(f"- {row[0]} covered by stories not done: {', '.join(undone)}")
        nfr = [r for rows in section_rows(lines, {"area", "área"}) for r in rows if len(r) > 1 and r[1].lower() not in NONE_VALUES]
        if nfr:
            reasons.append(f"{feature.parent.name}: {len(nfr)} non-functional requirement(s)")
        out.append("")

    out += ["## Decisions, assumptions, questions", ""]
    for rows in section_rows(epic_text.split("\n"), {"id"}):
        for row in rows:
            kind = row[0][:1]
            text = " | ".join(row)
            if kind == "Q" or (kind == "D" and "proposed" in text.lower()) or (kind == "D" and "propuesta" in text.lower()):
                out.append(f"- {text}")
    missing, found = test_refs(stories)
    out += ["", "## Tests named in reports", ""]
    out += missing or [f"- all {found} found in the repo"]
    if missing:
        out.append(f"- {found} found; the ones above are blockers: fix the report or the test before closing")
    out += ["", "## NOT RUN / NOT VERIFIED", ""]
    for name, text in [("EPIC.md", epic_text)] + [(s, v["text"]) for s, v in stories.items()]:
        out += [f"- {name}: {l.strip()}" for l in text.splitlines() if FLAG.search(l)]
    out += ["", "## QA pass", "", f"qa-reviewer in epic mode: **{'yes' if reasons else 'no'}**" + (f" ({'; '.join(reasons)})" if reasons else " (one wave, no non-functional requirements: this summary is the QA)")]
    print("\n".join(out))
    return 0


def epic_dirs():
    return sorted(p for p in EPICS.glob("E*") if p.is_dir() and (p / "EPIC.md").exists())


def deferred():
    """What was left for later, in every epic: read before starting a new one (03-execution §2.4)."""
    out = []
    for epic_dir in epic_dirs():
        lines = (epic_dir / "EPIC.md").read_text(encoding="utf-8").split("\n")
        for _, head, rows in tables(lines):
            col = next((k for k, c in enumerate(head) if c.lower() in DEFERRED_COLS), None)
            for row in [cells(lines[r]) for r in rows] if col is not None else []:
                if col < len(row) and row[col].lower() not in NONE_VALUES and not DONE_LATER.match(row[col]):
                    out.append(f"- {epic_dir.name} {row[0]}: {row[col]}")
        out += [f"- {epic_dir.name} {sid}: {v['fm'].get('title', '')} (story)" for sid, v in load(epic_dir).items()
                if v["fm"].get("status") == "deferred"]
    print("\n".join(out) or "ok: nothing deferred")
    return 0


def unclosed():
    """Epics with work already done that are still open: a release ships them as they are (03-execution §10)."""
    out = []
    for epic_dir in epic_dirs():
        stories = load(epic_dir)
        statuses = {sid: v["fm"].get("status", "") for sid, v in stories.items()}
        never_closed = epic_dir.name.startswith("E00")  # maintenance: only a half-done story counts
        started = "in-progress" in statuses.values() or (not never_closed and "done" in statuses.values())
        if not started or front((epic_dir / "EPIC.md").read_text(encoding="utf-8")).get("status") == "done":
            continue
        out.append(f"- {epic_dir.name}")
        out += [f"  - {sid} {st}" for sid, st in statuses.items() if st == "in-progress" or (st == "todo" and not never_closed)]
        out += [f"  - {sid}: {l.strip()}" for sid, v in stories.items() for l in test_sections(v["text"])[1].splitlines() if PENDING_REVIEW.search(l)]
    print("\n".join(out) or "ok: no shipped work in an epic that is still open")
    return 0


if __name__ == "__main__":
    if not EPICS.is_dir():
        sys.exit(f"run from the repo root: {EPICS} not found")
    args = sys.argv[1:]
    if args[:1] == ["--summary"] and len(args) == 2:
        sys.exit(summary(args[1]))
    if args == ["--deferred"]:
        sys.exit(deferred())
    if args == ["--unclosed"]:
        sys.exit(unclosed())
    if args not in ([], ["--write"]):
        sys.exit(__doc__)
    sys.exit(check(write=args == ["--write"]))
