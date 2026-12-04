#!/usr/bin/env python3
"""AI Kickstart git guard: a Claude Code PreToolUse hook on Bash.

Turns the git rules of 03-execution §9 into checks instead of prose, only in a repo that has
internal_docs/ (anywhere else it does nothing):

  block  --no-verify, `commit -n`, `-c core.hooksPath=...`   (skips the gitleaks hook)
  block  `git add -A|--all|-u|--update|.|:/|*`, `git commit -a`   (files are staged by name)
  ask    `git push`, creating or deleting a tag, `git config` of user.* or core.hooksPath

It reads the command the way a shell splits it (quotes, `&&`, `;`, `|`, here-documents), so a
commit message that mentions `git add -A` is not a command. A command built at run time
(variables, `$(...)`, `eval`, aliases) is out of reach: this stops the usual slips, it does not
prove none can happen. It looks at the session's working directory, not at a `cd` inside the
command. Turn it off for one session with AI_KICKSTART_GIT_GUARD=off.
Only the standard library.
"""
import json
import os
import re
import shlex
import sys
from pathlib import Path

SEPARATORS = {";", "&&", "||", "|", "&", "|&", "(", ")", "\n"}
HEREDOC = re.compile(r"<<-?\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1")
# git global options that take a separate value
GLOBAL_WITH_VALUE = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path", "--config-env"}
# short commit options whose value may be attached (`-mmsg`): stop reading a cluster there
COMMIT_ARG_SHORT = set("mFCctSu")
ADD_ALL = {"-A", "--all", "-u", "--update", "--no-ignore-removal", ".", "./", ":/", ":", "*"}
TAG_LIST = {"-l", "--list", "-v", "--verify", "--contains", "--no-contains", "--points-at", "--merged", "--no-merged", "--column", "--sort", "--format"}


def kickstart_repo(cwd):
    for d in [Path(cwd), *Path(cwd).parents]:
        if (d / ".git").exists():
            return (d / "internal_docs").is_dir()
    return False


def strip_heredocs(cmd):
    """Drop here-document bodies: they are data (often a commit message), not commands."""
    out, lines, i = [], cmd.split("\n"), 0
    while i < len(lines):
        out.append(lines[i])
        ends = [m.group(2) for m in HEREDOC.finditer(lines[i])]
        i += 1
        for end in ends:
            while i < len(lines) and lines[i].strip() != end:
                i += 1
            i += 1
    return "\n".join(out)


def segments(cmd):
    lex = shlex.shlex(strip_heredocs(cmd).replace("\n", " ; "), posix=True, punctuation_chars=";&|()")
    lex.whitespace_split = True
    try:
        tokens = list(lex)
    except ValueError:  # unbalanced quotes: fall back to a plain split
        tokens = cmd.split()
    seg = []
    for t in tokens:
        if t in SEPARATORS:
            if seg:
                yield seg
            seg = []
        else:
            seg.append(t)
    if seg:
        yield seg


def git_call(seg):
    """(config overrides, subcommand, args) if the segment runs git, else None."""
    for i, t in enumerate(seg):
        if os.path.basename(t) == "git":
            break
        if "=" in t or t in ("sudo", "command", "env", "exec", "nice", "time"):
            continue  # VAR=value prefixes and plain wrappers
        return None
    else:
        return None
    overrides, j = [], i + 1
    while j < len(seg) and seg[j].startswith("-"):
        opt = seg[j]
        if opt in GLOBAL_WITH_VALUE and j + 1 < len(seg):
            if opt == "-c":
                overrides.append(seg[j + 1])
            j += 2
            continue
        if opt.startswith("-c") and len(opt) > 2:
            overrides.append(opt[2:])
        j += 1
    if j >= len(seg):
        return overrides, None, []
    return overrides, seg[j], seg[j + 1:]


def short_flags(args, stop=frozenset()):
    """Letters of short option clusters (`-am` -> a, m), stopping where a value may be attached."""
    flags, skip = set(), False
    for a in args:
        if skip:
            skip = False
            continue
        if a == "--":
            break
        if a.startswith("-") and not a.startswith("--") and len(a) > 1:
            for k, ch in enumerate(a[1:]):
                flags.add(ch)
                if ch in stop:
                    skip = k == len(a) - 2  # value is the next token
                    break
    return flags


def check(seg):
    """('block' | 'ask', reason) or None."""
    call = git_call(seg)
    if not call:
        return None
    overrides, sub, args = call
    if any(o.lower().startswith("core.hookspath") for o in overrides):
        return "block", "`-c core.hooksPath=` skips the repo's git hooks (gitleaks). Commit normally; if the hook fails, fix the cause."
    if "--no-verify" in args:
        return "block", "`--no-verify` skips the gitleaks pre-commit hook (03-execution §9). If it fires, move the value out of the repo or add its fingerprint to .gitleaksignore with a reason."
    if sub == "commit":
        flags = short_flags(args, COMMIT_ARG_SHORT)
        if "n" in flags:
            return "block", "`git commit -n` is `--no-verify`: it skips the gitleaks hook (03-execution §9)."
        if "a" in flags or "--all" in args:
            return "block", "`git commit -a` stages every modified file. Stage the story's files by name with `git add <file>` (03-execution §9)."
    if sub == "add":
        flags = short_flags(args)
        if ADD_ALL & set(args) or flags & {"A", "u"}:
            return "block", "Stage files by name, never everything (`git add -A`, `.`, `-u`): 03-execution §9. List the story's files explicitly."
    if sub == "push":
        return "ask", "AI Kickstart: never push without an explicit order, and run check-sensitive first (03-execution §9). Did the user ask for this push?"
    if sub == "tag":
        opts = {a.split("=")[0] for a in args}
        listing = not args or opts & TAG_LIST or short_flags(args) & {"l", "n", "v"}
        if not listing:
            return "ask", "AI Kickstart: a tag is created only with the order to deploy (03-execution §10). Did the user ask for it?"
    if sub == "config":
        keys = [a for a in args if not a.startswith("-")]
        writes = len(keys) >= 2 or any(a.startswith("--unset") or a.startswith("--replace") for a in args)
        if keys and writes and (keys[0].lower().startswith("user.") or keys[0].lower() == "core.hookspath"):
            return "ask", f"AI Kickstart: `git config {keys[0]}` changes the git identity or the hooks; only with the user's approval (03-execution §9)."
    return None


def main():
    if os.environ.get("AI_KICKSTART_GIT_GUARD", "").lower() in ("off", "0", "false"):
        return 0
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return 0
    cmd = (data.get("tool_input") or {}).get("command") or ""
    if "git" not in cmd or not kickstart_repo(data.get("cwd") or os.getcwd()):
        return 0
    results = [r for r in (check(s) for s in segments(cmd)) if r]
    blocked = [reason for kind, reason in results if kind == "block"]
    if blocked:
        print("AI Kickstart git-guard: " + " ".join(dict.fromkeys(blocked)), file=sys.stderr)
        return 2
    if results:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": " ".join(dict.fromkeys(r for _, r in results)),
        }}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
