---
name: review-app
description: Apply AI Kickstart to an existing app, or bring an AI Kickstart project up to the current method. Adopt mode (no internal_docs/) - diagnosis with file:line, screenshots against a mocked backend, design review, proposed prototype, epic map, epics/stories, QA and CLAUDE.md on a branch. Align mode (internal_docs/ exists) - measures the project with kickstart-check.py, fixes docs and scaffold on a branch, removes stale copies, and turns what needs code into bug/refactor stories or new features. Use when the user says "review the app <x>", "analyse and improve <x>", "apply AI Kickstart to this repo", "align <x> with AI Kickstart", "update <x> to the method", "revisa la app <x>", "alinea <x> con Kickstart", "pon <x> al día" or similar.
---

# Review an existing app

The methodology lives in `../../methodology/` relative to this skill's folder; the plugin root is `../../`. **Mode**: if the repo has `internal_docs/Epics/`, it already follows AI Kickstart → **Align**; otherwise → **Adopt**. If the user asks for a full review of a Kickstart project ("revisión completa"), run Align first and then Adopt steps 3-5 and 8 on top.

## Align (an AI Kickstart project, up to the current method)

Every project is measured with the same script and upgraded with the same list (`07-upgrading.md`), so they all end in the same place. Deliver the whole package **without asking first**, except what the steps say. One project per session.

1. **Measure**: from the repo root, `python3 <plugin root>/scripts/kickstart-check.py`. Read-only; keep its output for the report. If K00 shows uncommitted changes (not just untracked build folders), stop and ask: they must be committed or stashed first.
2. **Branch** `chore/ai-kickstart-<plugin version>` from the default branch. Never the default branch itself.
3. **Read** `CLAUDE.md`, `internal_docs/README.md`, the EPICs' decisions (`D#`) and `07-upgrading.md` from the project's `ai-kickstart:` version (none: from Baseline). Note every **deliberate deviation** recorded there (a prototype kept outside the repo, Spanish file names): they are kept, not fixed.
4. **Fix docs and scaffold** (rows marked `auto`, plus `judge` rows you decide are drift), one commit per area, files staged by name, conventional messages (`chore(kickstart): …`, `docs(kickstart): …`):
   - build output into `.gitignore`; `.env` ignored [K00, K04];
   - `scripts/epic-status.py` and `.githooks/pre-commit` from `../../templates/` [K02];
   - local copies [K06]: diff each against the plugin's, move what is project-specific into `CLAUDE.md` → `Conventions`, then `git rm` it. If a copy holds something you cannot place, keep it and say why;
   - `CLAUDE.md` [K07, K08]: missing sections and the current `Story loop` and `NEVER` from `05-claude-md-template.md`, keeping every project-specific line;
   - file names [K09], frontmatter [K11], links [K12], `python3 scripts/epic-status.py --write` [K13];
   - test references [K14]: when the test exists under another name or was merged, fix the reference;
   - `### Impact` [K16] on each open candidate that really touches a migration, auth or a public API, written from the code;
   - design [K18]: the renders ignored in `.gitignore`. A prototype made before `08-design.md` is not redone here: a feature "Redesign with the design method" goes into the epic map, `proposed`, and the user decides. A prototype missing its contract [K17] is a story.
   **Never app code, tests or CI**: those are step 5.
5. **Stories for what needs code** (`03-execution` §2.1), Ready per the DoR: tests named but never written [K14] (one `Kind: bug` story per epic), a release workflow for a deployed app [K05], and every gate that fails when you run the story and epic gates from `CLAUDE.md` once (`NOT RUN` with the reason if it cannot run). They go to `Epics/E00-maintenance/` (create its `EPIC.md` if missing, `02-templates`); something bigger than a few stories becomes a feature or an epic in the epic map, `proposed`. `python3 scripts/epic-status.py --write`, one commit.
6. **Report** `internal_docs/QA/YYYY-MM-DD-kickstart-alignment.md` (with frontmatter): version from → to; the check table before and after (run the script again); commits; stories and features created; deviations kept and why; what needs the user (`approve` rows such as `git config core.hooksPath .githooks`, `proposed` features); open questions. Every row still not `ok` is explained there. Then set `ai-kickstart: <plugin version>` in `internal_docs/README.md`'s frontmatter, link the report from it, and commit.
7. **Summary** to the user: what changed, stories created, what they must approve. Never push or merge: remind them to run `check-sensitive` before pushing the branch.

## Adopt (an app without the method)

Deliver the whole package **without asking first**: new decisions are recorded as `proposed` and questions go at the end, in `internal_docs/README.md`. Everything goes on a `chore/ai-kickstart` branch of the repo, under `internal_docs/`. **Language**: that of the app's existing docs; if there are none, it is the only question asked up front (English or Spanish).

0. **Prerequisites**: `security-audit` at the pinned commit (check in `03-execution` §7). Missing: report it and offer the install block, with approval; the light review works without it. Copy `../../templates/security-audit-prompt.md` to the project's `Security/` folder in the user's personal notes (never the repo), filled in: the full audit is theirs to launch.
1. **Local repo** (to clone a private one, use `gh repo clone`). Branch `chore/ai-kickstart`.
2. **Old docs**: if the repo already has documentation, reorganise it with `git mv` (history keeps it); if it lives outside the repo, don't delete it.
3. **`Architecture/02-diagnosis.md`**: findings with `file:line`, an area / severity / epic table and baseline gates (anything not run: `NOT RUN`). For a large repo, read-only subagents.
4. **Real screenshots** with Playwright against a **mocked** backend (`page.route`, `routeWebSocket`) with made-up data, never against production. In `Design/screenshots/YYYY-MM-DD-current-*.png`.
5. **`Design/01-design-review.md`**: critical issues, improvements, craft details, what works and platform, plus `design-reviewer` in `app` mode on the screenshots (anti-AI verdict). The screenshots and the app's routes are the **coverage list** for the new prototype, and its name, logo and icon are the existing brand (`08-design.md` step 1).
6. **Epic map (paragraph + feature sketch) and screen inventory**: the prototype's brief. If the stack is being migrated, use the default stack in `06-questionnaire-and-stack.md`.
7. **`Design/prototype.html`** with the five steps of `08-design.md` (the references and direction choice are the questions that interrupt the package: ask them when you get there, everything else stays as `proposed`). Hard gate, `proposed` until the user approves it. `Design/README.md` with tokens, computed contrast and the parity matrix.
8. **Epics, features, stories and QA**, after the prototype, in one pass. Diagnosis findings that need no new design become stories of `Kind: bug` or `refactor` (`03-execution` §2.1), with `### Impact` where it applies.
9. **`internal_docs/Ideas/README.md`** (02-templates) with the improvement ideas the review found that are not yet decided, as `to evaluate`; and **`internal_docs/README.md`** with epics, a link to the ideas, open questions, the launch prompt and `ai-kickstart: <plugin version>` in its frontmatter.
10. **`CLAUDE.md`** (`05-claude-md-template.md`) the `.githooks/pre-commit` hook (from `../../templates/githooks/`; enable it only with approval) and `scripts/epic-status.py` (from `../../templates/scripts/`); if the app is deployed and has no release workflow, `.github/workflows/release.yml` (from `../../templates/workflows/`). Finish with `python3 ../../scripts/kickstart-check.py`: every row not `ok` is fixed or explained in the summary. **Local** commit; never push unless asked, and run `check-sensitive` before.
11. Short summary: serious findings, design proposal and what the user has to approve.
