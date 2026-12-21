#!/usr/bin/env python3
"""How far an existing project is from the current AI Kickstart method.

Run from the project's repo root:  python3 <plugin>/scripts/kickstart-check.py
Read-only: it changes nothing. It prints a markdown checklist that `review-app` (align mode)
works from, so every project is measured against the same list. Only the standard library.

Each row: ID · check · result (ok / drift / missing / info) · evidence · fix, where fix is
  auto      the skill applies it on the alignment branch (docs and scaffold only, never app code)
  approve   it changes how the repo behaves: ask the user first
  judge     read the evidence first: it may be a deliberate deviation recorded in CLAUDE.md or a D#
  story     it needs code or tests: a story in E00-maintenance (or a new feature/epic if bigger)
"""
import json
import re
import subprocess
import sys
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent
TEMPLATES = PLUGIN / "templates"
DOCS = Path("internal_docs")
EPICS = DOCS / "Epics"
FRONT_KEYS = ("type", "title", "description", "tags", "timestamp", "status")
REQUIRED = {
    "internal_docs/README.md": [],
    "internal_docs/Architecture/00-vision.md": [],
    "internal_docs/Architecture/01-architecture.md": ["internal_docs/Architecture/01-arquitectura.md"],
    "internal_docs/Design/prototype.html": ["internal_docs/Design/prototipo.html"],
    "internal_docs/Design/README.md": [],
    "internal_docs/Epics/00-epic-map.md": ["internal_docs/Epics/00-mapa-epicas.md"],
    "internal_docs/Epics/00-screen-inventory.md": ["internal_docs/Epics/00-inventario-pantallas.md"],
    "internal_docs/QA/00-qa.md": [],
    "internal_docs/Ideas/README.md": [],
}
CLAUDE_SECTIONS = ("Where things are", "Commands", "Story loop", "NEVER", "Conventions")
# what the current CLAUDE.md template says that older ones do not (05-claude-md-template)
CLAUDE_MARKERS = {
    "tests first in the story loop": r"TESTS FIRST",
    "story kinds (bug / change / refactor)": r"\bKind\b",
    "bugs after an epic go to E00-maintenance": r"E00-maintenance",
    "tests named as path::test name": r"path::test name",
    "Impact for migrations, auth, public API": r"Impact",
    "new ideas go to Ideas/README.md": r"Ideas/README\.md",
}
RISKY = re.compile(r"migrat|\bauth|login|password|contraseñ|token|permis|\brole|\brol\b|endpoint|\bapi\b", re.I)
ROWS = []


def row(cid, check, result, evidence="", fix=""):
    ROWS.append((cid, check, result, evidence, fix))


def run(cmd, **kw):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, **kw)
    except OSError as e:
        return subprocess.CompletedProcess(cmd, 127, "", str(e))


def front(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    return {l.split(":", 1)[0].strip(): l.split(":", 1)[1].strip() for l in m.group(1).splitlines() if ":" in l and not l.startswith(" ")}


def short(items, n=6):
    items = list(items)
    return ", ".join(f"`{i}`" for i in items[:n]) + (f" (+{len(items) - n})" if len(items) > n else "")


def plugin_version():
    try:
        return json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())["version"]
    except (OSError, ValueError, KeyError):
        return "?"


def check_repo():
    st = run(["git", "status", "--porcelain"])
    entries = st.stdout.splitlines()
    changed = [l[3:] for l in entries if not l.startswith("??")]
    untracked_dirs = [l[3:] for l in entries if l.startswith("??") and l.endswith("/")]
    untracked_files = [l[3:] for l in entries if l.startswith("??") and not l.endswith("/")]
    branch = run(["git", "branch", "--show-current"]).stdout.strip()
    evidence = [f"branch `{branch}`"]
    if changed or untracked_files:
        evidence.append(f"uncommitted: {short(changed + untracked_files)}")
    if untracked_dirs:
        evidence.append(f"untracked folders (build output? missing from .gitignore): {short(untracked_dirs)}")
    fixes = []
    if changed or untracked_files:
        fixes.append("approve: the user commits or stashes them first")
    if untracked_dirs:
        fixes.append("auto: add the build-output folders to .gitignore (ask about any that is not)")
    row("K00", "clean working tree before aligning", "ok" if len(evidence) == 1 else "drift", "; ".join(evidence), "; ".join(fixes))


def check_version():
    want = plugin_version()
    readme = DOCS / "README.md"
    fm = front(readme.read_text(encoding="utf-8")) if readme.exists() else None
    have = (fm or {}).get("ai-kickstart", "")
    row("K01", "method version recorded (`ai-kickstart:` in internal_docs/README.md frontmatter)",
        "ok" if have == want else "drift", f"project `{have or 'none'}`, plugin `{want}`",
        "" if have == want else f"auto: apply 07-upgrading from `{have or 'the start'}` to `{want}`, then set it")


def check_scaffold():
    for rel, tpl in (("scripts/epic-status.py", "scripts/epic-status.py"), (".githooks/pre-commit", "githooks/pre-commit")):
        p, t = Path(rel), TEMPLATES / tpl
        if not p.exists():
            row("K02", f"`{rel}` from the plugin template", "missing", "", "auto: copy from the template")
        elif p.read_bytes() != t.read_bytes():
            row("K02", f"`{rel}` from the plugin template", "drift", "differs from the template", "auto: copy from the template (check first it has no project-specific change)")
        else:
            row("K02", f"`{rel}` from the plugin template", "ok")
    hp = run(["git", "config", "core.hooksPath"]).stdout.strip()
    row("K03", "gitleaks hook enabled (`core.hooksPath=.githooks`)", "ok" if hp == ".githooks" else "drift",
        f"core.hooksPath `{hp or 'unset'}`", "" if hp == ".githooks" else "approve: `git config core.hooksPath .githooks`")
    gi = Path(".gitignore").read_text(encoding="utf-8") if Path(".gitignore").exists() else ""
    env_ignored = bool(re.search(r"^/?\.env\b", gi, re.M))
    example = Path(".env.example").exists()
    row("K04", "`.env` ignored, `.env.example` present", "ok" if env_ignored and example else "drift",
        f".gitignore has .env: {'yes' if env_ignored else 'no'}; .env.example: {'yes' if example else 'no'}",
        "" if env_ignored and example else "auto: add `.env` to .gitignore; `.env.example` only if the app reads environment variables")
    wf = Path(".github/workflows/release.yml")
    row("K05", "release workflow (if the app is deployed)", "ok" if wf.exists() else "missing", "",
        "" if wf.exists() else "judge: only if deployed; then a story to adopt templates/workflows/release.yml")


def check_local_copies():
    shadows = []
    for a in sorted((PLUGIN / "agents").glob("*.md")):
        if (Path(".claude/agents") / a.name).exists():
            shadows.append(f".claude/agents/{a.name}")
    for s in sorted(p.name for p in (PLUGIN / "skills").iterdir() if p.is_dir()):
        if (Path(".claude/skills") / s).exists():
            shadows.append(f".claude/skills/{s}/")
    row("K06", "no local copies shadowing the plugin's agent and skills", "ok" if not shadows else "drift",
        (short(shadows) + ": a project copy wins over the plugin's when called by its short name, so the project runs an old version") if shadows else "",
        "judge: move what is project-specific into CLAUDE.md (Conventions), then `git rm` the copy" if shadows else "")


def section(text, title):
    m = re.search(rf"^##\s+{re.escape(title)}.*$", text, re.M | re.I)
    if not m:
        return None
    rest = text[m.end():]
    n = re.search(r"^##\s", rest, re.M)
    return rest[: n.start()] if n else rest


def check_claude_md():
    p = Path("CLAUDE.md")
    if not p.exists():
        row("K07", "CLAUDE.md from 05-claude-md-template", "missing", "", "auto: from the template, filled in from the repo")
        return
    text = p.read_text(encoding="utf-8")
    absent = [s for s in CLAUDE_SECTIONS if section(text, s) is None]
    row("K07", "CLAUDE.md sections of 05-claude-md-template", "ok" if not absent else "drift", f"missing: {short(absent)}" if absent else "",
        "auto: add them; keep every project-specific line" if absent else "")
    stale = [k for k, rx in CLAUDE_MARKERS.items() if not re.search(rx, text)]
    row("K08", "CLAUDE.md story loop and NEVER list are current", "ok" if not stale else "drift", f"missing: {'; '.join(stale)}" if stale else "",
        "auto: replace the `Story loop` section and the first NEVER line with the template's, keep project-specific rules" if stale else "")


def check_structure():
    missing, spanish = [], []
    for want, alts in REQUIRED.items():
        if Path(want).exists():
            continue
        alt = next((a for a in alts if Path(a).exists()), None)
        (spanish if alt else missing).append(f"{alt} → {want}" if alt else want)
    if spanish:
        row("K09", "file names in English (01-methodology)", "drift", short(spanish), "auto: `git mv` and fix the links to them (judge first if CLAUDE.md records it as a decision)")
    fix = []
    if "internal_docs/Ideas/README.md" in missing:
        fix.append("auto: `Ideas/README.md` from 02-templates (07-upgrading 1.9.0)")
    if [m for m in missing if m != "internal_docs/Ideas/README.md"]:
        fix.append("judge: may live elsewhere by a recorded decision (e.g. the prototype in personal notes); otherwise a story")
    row("K10", "internal_docs structure (02-templates)", "ok" if not missing else "missing", short(missing), "; ".join(fix))


def notes():
    """Notes that carry frontmatter: release notes (Releases/vX.Y.Z.md, 03-execution §10) do not."""
    return sorted(p for p in DOCS.rglob("*.md") if p.is_file() and "Releases" not in p.relative_to(DOCS).parts)


def check_frontmatter_links():
    bad_fm, broken, wiki = [], [], []
    for p in notes():
        text = p.read_text(encoding="utf-8", errors="replace")
        fm = front(text)
        lacking = [k for k in FRONT_KEYS if not fm or k not in fm]
        if lacking:
            bad_fm.append(f"{p.relative_to(DOCS)} ({', '.join(lacking)})")
        body = re.sub(r"```.*?```", "", text, flags=re.S)
        body = re.sub(r"`[^`\n]*`", "", body)
        if re.search(r"\[\[[^\]]+\]\]", body):
            wiki.append(str(p.relative_to(DOCS)))
        for target in re.findall(r"\]\(([^)\s]+)\)", body):
            if re.match(r"[a-z]+:|#|mailto:", target) or "{{" in target:
                continue
            path = target.split("#")[0]
            if path and not (p.parent / path).exists():
                broken.append(f"{p.relative_to(DOCS)} → {path}")
    row("K11", "frontmatter on every note (type, title, description, tags, timestamp, status)", "ok" if not bad_fm else "drift",
        f"{len(bad_fm)} notes: {short(bad_fm, 4)}" if bad_fm else "", "auto: add the missing keys (timestamp from git log; status `active` for reference notes)" if bad_fm else "")
    row("K12", "relative links resolve, no wikilinks", "ok" if not (broken or wiki) else "drift",
        "; ".join(x for x in (f"{len(broken)} broken: {short(broken, 4)}" if broken else "", f"wikilinks in {short(wiki, 3)}" if wiki else "") if x),
        "auto: fix the path, or remove the link if the target is gone" if broken or wiki else "")


def check_status_and_tests():
    es = TEMPLATES / "scripts" / "epic-status.py"
    if not EPICS.is_dir():
        row("K13", "story status is the source of truth (`epic-status.py`)", "missing", "no internal_docs/Epics", "judge")
        return
    r = run([sys.executable, str(es)])
    lines = [l for l in r.stdout.splitlines() if l and not l.startswith("ok:")]
    row("K13", "story status is the source of truth (`epic-status.py`)", "ok" if r.returncode == 0 else "drift",
        f"{len(lines)} mismatches: {short(lines, 3)}" if lines else "", "auto: `epic-status.py --write`; the rest by hand" if r.returncode else "")
    per_epic, legacy = {}, 0
    epic_ids = sorted({m.group() for p in EPICS.iterdir() if p.is_dir() for m in [re.match(r"E\d+", p.name)] if m})
    for eid in epic_ids:
        out = run([sys.executable, str(es), "--summary", eid]).stdout
        part = out.split("## Tests named in reports", 1)[-1].split("## NOT RUN", 1)[0]
        found = [l for l in part.splitlines() if l.startswith("- **")]
        if found:
            per_epic[eid] = found
    for p in EPICS.rglob("US-*.md"):
        t = p.read_text(encoding="utf-8", errors="replace")
        if (front(t) or {}).get("status") == "done" and not re.search(r"^##\s+(Report|Informe)\b", t, re.M):
            legacy += 1
    n = sum(len(v) for v in per_epic.values())
    row("K14", "tests named in done stories exist in the repo", "ok" if not n else "drift",
        "; ".join(f"{e}: {len(v)}" for e, v in per_epic.items()) + (" (details: `epic-status.py --summary E0N`)" if n else ""),
        "judge: a renamed or merged test → fix the docs (auto); a test that was never written → one `Kind: bug` story per epic in E00-maintenance" if n else "")
    row("K15", "done stories keep their report in `## Report`", "info", f"{legacy} done stories without it (older format)" if legacy else "",
        "none: older reports are not rebuilt; new stories follow 03-execution §8" if legacy else "")


def check_impact():
    need = []
    for p in sorted(EPICS.rglob("US-*.md")) if EPICS.is_dir() else []:
        t = p.read_text(encoding="utf-8", errors="replace")
        if (front(t) or {}).get("status") in ("todo", "in-progress") and RISKY.search(t) and not re.search(r"^###?\s+(Impact|Impacto)\b", t, re.M):
            need.append(str(p.relative_to(EPICS)))
    row("K16", "open stories touching migrations, auth or a public API have `### Impact`", "ok" if not need else "drift",
        f"{len(need)} candidates (keyword match): {short(need, 4)}" if need else "",
        "judge: confirm each candidate really is risky, then write its Impact (03-execution §2.2) from the code" if need else "")


def check_design():
    proto = DOCS / "Design" / "prototype.html"
    if not proto.exists():
        return
    html = proto.read_text(encoding="utf-8", errors="replace")
    lacks = [k for k, rx in (("`#screen-` sections", r'id="screen-'), ("`data-testid`", r"data-testid=")) if not re.search(rx, html)]
    row("K17", "prototype contract: `#screen-{id}` sections and `data-testid` (01-methodology phase 4)", "ok" if not lacks else "drift",
        f"missing: {', '.join(lacks)}" if lacks else "", "" if not lacks else "story: the prototype is the parity tests' source; judge first if a D# keeps it elsewhere")
    record = DOCS / "Design" / "directions.md"
    gi = Path(".gitignore").read_text(encoding="utf-8") if Path(".gitignore").exists() else ""
    ignored = all(x in gi for x in ("Design/references/*.png", "Design/shots/"))
    fix = []
    if not record.exists():
        fix.append("judge: the prototype predates the design method (08-design); propose a redesign feature, `proposed` (07-upgrading 1.10.0)")
    if not ignored:
        fix.append("auto: ignore `internal_docs/Design/references/*.png` and `internal_docs/Design/shots/`")
    row("K18", "design method record (`Design/directions.md`) and its renders ignored (08-design)", "ok" if not fix else "drift",
        f"directions.md: {'yes' if record.exists() else 'no'}; renders ignored: {'yes' if ignored else 'no'}", "; ".join(fix))


def main():
    if not Path(".git").exists():
        sys.exit("run from the repo root")
    if not DOCS.is_dir():
        print("# AI Kickstart alignment check\n\nNo `internal_docs/`: this is not an AI Kickstart project yet. Use review-app's full mode.")
        return 0
    for f in (check_repo, check_version, check_scaffold, check_local_copies, check_claude_md, check_structure,
              check_frontmatter_links, check_status_and_tests, check_impact, check_design):
        f()
    out = [f"# AI Kickstart alignment check — {Path.cwd().name}", "", f"Plugin `{plugin_version()}`. Read-only; fixes are applied by review-app in align mode.", "",
           "| ID | Check | Result | Evidence | Fix |", "|---|---|---|---|---|"]
    for r in ROWS:
        out.append("| " + " | ".join(c.replace("|", "\\|") for c in r) + " |")
    todo = sum(1 for r in ROWS if r[2] in ("drift", "missing"))
    out += ["", f"{todo} to align, {sum(1 for r in ROWS if r[2] == 'ok')} ok."]
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
