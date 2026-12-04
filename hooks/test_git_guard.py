"""Cases for git-guard.py: python3 hooks/test_git_guard.py (no dependencies; creates two throwaway repos)."""
import json, os, subprocess, sys, tempfile

G = os.path.join(os.path.dirname(os.path.abspath(__file__)), "git-guard.py")
NV = "--no-" + "verify"
root = tempfile.mkdtemp()
K, P = os.path.join(root, "kick"), os.path.join(root, "plain")
os.makedirs(os.path.join(K, "internal_docs"))
os.makedirs(P)
for d in (K, P):
    subprocess.run(["git", "init", "-q", d], check=True)

def run(cmd, cwd, env=None):
    e = dict(os.environ, **(env or {}))
    r = subprocess.run([sys.executable, G], input=json.dumps({"tool_input": {"command": cmd}, "cwd": cwd}), capture_output=True, text=True, env=e)
    if r.returncode == 2:
        return "block"
    if '"ask"' in r.stdout:
        return "ask"
    return "allow" if r.returncode == 0 else f"error {r.returncode}: {r.stderr}"

cases = [
    ("block", K, f'git commit {NV} -m "x"'),
    ("block", K, 'git commit -nm "x"'),
    ("allow", K, 'git commit -m "fix: handle -n flag"'),
    ("allow", K, "git commit -mfix-n"),
    ("block", K, 'git commit -am "x"'),
    ("block", K, "git commit --all -m x"),
    ("allow", K, 'git commit -m "never git add -A here; ok"'),
    ("block", K, "git -c core.hooksPath=/dev/null commit -m x"),
    ("block", K, "git add -A"),
    ("block", K, "git add ."),
    ("block", K, "git add -u"),
    ("block", K, "cd x && git add --all && git commit -m y"),
    ("allow", K, "git add src/a.ts internal_docs/Epics/E01/US-001.md"),
    ("allow", K, "git add -p src/a.ts"),
    ("ask", K, "git push"),
    ("ask", K, "git push -u origin feat/x"),
    ("block", K, f"git push {NV}"),
    ("allow", K, "git tag"),
    ("allow", K, 'git tag -l "v*"'),
    ("allow", K, "git tag --list"),
    ("ask", K, "git tag v1.2.0"),
    ("ask", K, 'git tag -a v1.2.0 -m "release"'),
    ("ask", K, "git config user.email a@b.c"),
    ("allow", K, "git config user.email"),
    ("allow", K, "git config --get user.name"),
    ("ask", K, "git config core.hooksPath .githooks"),
    ("allow", K, "git status && git log --oneline -5 | head"),
    ("allow", K, 'echo "git push" > notes.txt'),
    ("allow", K, "git commit -F - <<'EOF'\nfeat: x\n\nnever git add -A or git push\nEOF"),
    ("ask", K, "git commit -F - <<'EOF'\nmsg\nEOF\ngit push"),
    ("allow", K, "GIT_EDITOR=true git rebase --continue"),
    ("block", K, f"GIT_X=1 git commit {NV}"),
    ("allow", K, "git diff --stat HEAD~1"),
    ("allow", P, "git add -A && git push"),
    ("allow", os.path.join(K, "internal_docs"), "git status"),
    ("block", os.path.join(K, "internal_docs"), "git add ."),
    ("allow", K, "git commit -m 'unbalanced"),
]
fails = 0
for exp, cwd, cmd in cases:
    got = run(cmd, cwd)
    ok = got == exp
    fails += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {got:6} {cmd!r}")
got = run("git add -A", K, {"AI_KICKSTART_GIT_GUARD": "off"})
print(("ok  " if got == "allow" else "FAIL"), got, "with AI_KICKSTART_GIT_GUARD=off")
fails += got != "allow"
print(f"\n{len(cases) + 1 - fails}/{len(cases) + 1} ok")
sys.exit(1 if fails else 0)
