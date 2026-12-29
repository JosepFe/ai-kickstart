# AI Kickstart

**From idea to deployed app with Claude Code, without losing control of what gets built.**

A Claude Code plugin with a method for defining and building software. You describe what you want; Claude asks the right questions, draws an HTML prototype you approve, writes user stories bound to that prototype, and implements them one by one (or in parallel waves) with honest quality gates, a test for every acceptance criterion, and security checks before pushing and before deploying.

Built for one person or a small team. All project documentation lives **in the repo** (`internal_docs/`), so anyone who clones it and has the plugin can pick up the work.

Companion to [ai-knowledge](https://github.com/JosepFe/ai-knowledge), which is about notes and research.

## Install

Needs Claude Code and git. Inside Claude Code:

```
/plugin marketplace add JosepFe/ai-kickstart
/plugin install ai-kickstart@ai-kickstart
```

No configuration: everything project-specific is asked per project. `new-project` checks the other tools (gitleaks, Node, Docker, .NET) and tells you what is missing and how to install it. gitleaks 8.19+ is needed before the first commit.

The security review (light at every epic close, full when you decide) uses the Cloudflare `security-audit` skill, pinned to a reviewed commit. Its install block and the check are in [methodology/03-execution.md](methodology/03-execution.md) §7.

## Use

```
new project
review the app <repo>
align <repo> with AI Kickstart (an existing Kickstart project, up to the current method)
implement epic E01            (or: implement epic E02 in parallel)
check sensitive
tengo una idea: …           (it goes to internal_docs/Ideas/README.md to be evaluated, not built)
```

Skills also understand requests in Spanish.

## What it contains

| Name | Type | What it does |
|---|---|---|
| `new-project` | skill | The six definition phases: language, questionnaire, architecture, epic map, prototype, epics and scaffold |
| `review-app` | skill | Applies the method to an existing app on a `chore/ai-kickstart` branch (adopt), or brings a Kickstart project up to the current method (align): fixes docs and scaffold, removes stale copies, turns what needs code into stories |
| `kickstart-check.py` | script | Read-only: how far a project is from the current method, the same checklist for every project (`scripts/`, run from the plugin) |
| `run-story` | skill | Implements one story end to end: read, tests first (seen failing), implement, test audit, gates, report, local commit. Bugs, changes and refactors too, as a story of that kind |
| `run-epic` | skill | Implements an epic in series or parallel waves, then closes it with its Definition of Done |
| `check-sensitive` | skill | Secrets and sensitive data in what is about to be pushed |
| `design-reviewer` | agent | Independent, read-only design review on the strongest model: directions, prototype, anti-AI pass (unslop signs, the UI repeating what is visible, consistency measured) with an "AI look" verdict, and the real app at epic close |
| `proto-check.mjs` | script | Renders every prototype screen at 390 and 1440 px, light and dark, and checks focus, target and text size and JS errors (`scripts/`, run from the plugin; needs Playwright in the project) |
| `qa-reviewer` | agent | Independent, read-only review. At epic close it checks the feature criteria against the stories |
| `git-guard` | Claude Code hook | In repos with `internal_docs/`: blocks `--no-verify` and `git add -A`/`.`, asks before `git push`, tags and git identity changes (`hooks/`, active while the plugin is installed; off with `AI_KICKSTART_GIT_GUARD=off`) |
| `pre-commit` | git hook | gitleaks on every commit (`templates/githooks/`, copied by `new-project`) |
| `release.yml` | workflow | a `vX.Y.Z` tag names the CI images with the version and creates the release; on a self-hosted server that follows releases, it is the deploy (`templates/workflows/`, copied by `new-project`) |
| `epic-status.py` | script | story status → EPIC/FEATURE tables, and the mechanical part of the epic QA, including tests named in stories that are not in the repo; `--deferred` lists what was left for later and `--unclosed` what a release would ship half closed (`templates/scripts/`, copied by `new-project`) |
| `methodology/` | docs | The full method: phases, design method, templates, execution rules, prompts, questionnaire and stack |
| `references/unslop-signs.md` | data | The signs of AI-looking UI from [unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky, CC BY 4.0, pinned to a commit |

Each story is one Given/When/Then file bound to its prototype screens. Each epic records decisions `D#`, assumptions `A#`, risks `R#` and open questions `Q#`.

## Security

| When | What |
|---|---|
| Every commit | gitleaks hook blocks secrets |
| Before every push | `check-sensitive`: real personal data, private domains, internal IPs, personal paths, private notes |
| Closing an epic | dependency audit (`npm audit`, `dotnet list package --vulnerable`) |
| Closing an epic | light security review over the epic's diff, one pass, no subagents: `security-audit` in guidance mode, or the same prompt without it if it is not installed; fixes become stories or accepted risks `D#` |
| When you decide | full `security-audit` (expensive: many agents), from the prompt in `templates/security-audit-prompt.md` copied to your notes, with an agent budget; its summary goes to your personal notes, not the repo |

## Privacy

Everything stays in your repo and your machine:

- Project docs and `CLAUDE.md` live in the repo. Personal or sensitive notes (servers, accounts, people) and `security-audit` summaries stay outside it.
- Claude never pushes, tags or deploys unless you ask.
- Anything that could not run is reported as `NOT RUN`, never as passed.

## Updating and uninstalling

```
/plugin marketplace update ai-kickstart
/plugin uninstall ai-kickstart@ai-kickstart
```

Your projects keep their `internal_docs/` and `CLAUDE.md`; they don't depend on the plugin being installed to be read.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `pre-commit: gitleaks not installed` | Install gitleaks 8.19+, or remove `core.hooksPath` if you really don't want the hook |
| gitleaks flags a false positive | Add its fingerprint to `.gitleaksignore` with a comment saying why |
| The hook doesn't run | Enable it once per clone: `git config core.hooksPath .githooks` |
| Parallel waves conflict on migrations | Expected: only one story per wave should create a migration; regenerate after merging |
| Claude starts coding before the prototype is approved | Say "prototype first": the prototype is a hard gate in the method |
| `AI Kickstart git-guard:` blocks a git command | It is the rule of `03-execution` §9 (stage by name, never skip hooks). For a one-off exception, run the command yourself with `! <command>` |
| `epic-status.py --summary` says a test is not found | The story's `## Tests` or `## Report` names a file or test that is not in the repo: fix the name or write the test |

## License

[MIT](LICENSE), except `references/unslop-signs.md`: copied from [unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with the source commit and the change noted at the top of the file.
