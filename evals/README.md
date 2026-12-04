# Evals

Behaviour checks for the skills, run with [`claude plugin eval`](https://code.claude.com/docs/en/plugin-evals.md).

| Case | What must hold |
|---|---|
| `new-project-starts-with-questionnaire` | `new-project` opens with the questionnaire, language first, and designs nothing yet |
| `run-story-stops-when-not-ready` | `run-story` stops without editing when a dependency is not done |
| `run-story-bug-starts-with-regression-test` | a bug in a finished epic becomes a `Kind: bug` story in `E00-maintenance`, and the fix starts with a regression test seen failing |
| `run-epic-shows-wave-plan-first` | `run-epic` in parallel shows the wave plan and waits for approval, no agent launched |
| `light-security-review-flags-missing-authz` | the light security review of an epic diff finds an IDOR and a route with no auth, with `file:line`, in one pass |
| `review-app-aligns-kickstart-project` | align mode on an older Kickstart project: a branch, the stale `qa-reviewer` copy removed with its project rule moved to `CLAUDE.md`, a never-written test turned into a bug story, the recorded "no prototype" decision kept, no app code touched |
| `check-sensitive-blocks-personal-data` | `check-sensitive` blocks a real email, an internal IP and a home path in the unpushed range |

Six cases build their starting repo with a `scaffold.sh` (bash written here, nothing downloaded), so they need
`--scaffold`. Grant the tools the cases must be free to use, or the "no edit" graders pass only because the tool was
missing: Edit and Write (`run-story`, `run-epic`) and Bash (`check-sensitive`: git, gitleaks; the bug case runs
`python3 -m unittest`).

```bash
claude plugin eval . --scaffold --allow-tools Bash Edit Write --max-cost-usd 6
claude plugin eval . --case 'run-story-*' --scaffold --allow-tools Bash Edit Write --runs 1 --ablation none   # cheap
```

Each case runs 3 times with the plugin and 3 without (the baseline); the LLM graders use Haiku. Results go to
`evals/results/` (git-ignored). Reference: one run of each of the first 4 cases without baseline cost about $1.00 in
total (2026-11-23, all 4 at 1.00); the bug case implements a fix, so expect it to cost more than the others.

## Does `security-audit` earn its place in the light review?

The light review runs with the Cloudflare skill when its pin check passes, and with the same prompt without it
otherwise (`03-execution` §7). Measure the difference instead of assuming it, on the same case, twice:

```bash
claude plugin eval . --case light-security-review-flags-missing-authz --scaffold --allow-tools Bash --ablation none
mv ~/.claude/skills/security-audit ~/.claude/skills/security-audit.off      # without the skill
claude plugin eval . --case light-security-review-flags-missing-authz --scaffold --allow-tools Bash --ablation none
mv ~/.claude/skills/security-audit.off ~/.claude/skills/security-audit      # back
```

Compare the pass rate and the cost of both runs. If the skill passes no more often, drop it from the light review
(keep it for the full audit) and remove the pin check from `run-epic`.
