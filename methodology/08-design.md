---
type: how-to
title: "AI Kickstart — Design method"
description: "How the prototype gets a look of its own: context, real references voted by the user, 2-3 directions, prototype with render, reviews and an anti-AI pass at every step"
tags: [ai-kickstart, design, prototype, anti-ai]
timestamp: 2026-12-21T00:00:00Z
status: active
---

# Design method

Phase 4 of [01-methodology](01-methodology.md) builds the prototype in five steps, so the app looks like it belongs to its sector and its users, not like every other generated UI. The screen inventory (phase 3) stays the brief: this method decides how the screens look, not which screens exist.

| When | What runs |
|---|---|
| `new-project` phase 4, `review-app` adopt | The five steps |
| A visual change to an approved prototype (a story, a bug, a new screen) | The **short loop** (§Short loop) on the screens that change |
| Epic close, on the real app | The **app pass** (§After implementation) |

**Anti-AI pass**: the `design-reviewer` agent in `anti-ai` mode, with the signs in [`../references/unslop-signs.md`](../references/unslop-signs.md) and the repetition and consistency checks in §Checklist. It runs at every step below and again after implementation. In briefs for agents that design, the same list goes in as "never do this", so less has to be fixed later.

Cost, for planning: the five steps took 15-20 subagent runs on two real projects. The short loop costs one render and one review.

## Step 1 — Context

Ask, with options, only what the kickoff and the questionnaire don't answer:

- **Kind of product**: daily-use app, work tool, dashboard, content site, landing page.
- **Sector and users**: who opens it, how often, where (phone on the sofa, desktop at work).
- **Tone**: for example warm and homely, calm and precise, bold. One or two words the user picks.
- **Existing brand**: name, logo, app icon, colours, fonts already in the repo (`favicon.svg`, manifest, styles) or given by the user. **What exists is kept** unless the user decides otherwise; a redesign that drops the logo is a bug.
- What must stay fixed (a colour that means something, like "blue = watering").

Written to `Design/references/00-context.md`.

## Step 2 — Real references

An agent that can write files (a read-only explorer cannot save screenshots) finds and captures **6-10 real references** from the sector and from products with the same kind of use:

- **For an app, screens inside the app**, never its marketing site: App Store screenshots through the iTunes Search API (`https://itunes.apple.com/search?entity=software&term=<name>`, field `screenshotUrls`), Google Play or Mobbin-like galleries. For a web tool, its working screen, not its landing page.
- Each reference: name, link, what to take from it (layout, density, type, colour, a component).
- Numbered boards with Playwright (`Design/references/board-*.png`), and the user votes 2-4 with a question with options. A reference they reject says something too: write why.
- If a capture fails, replace it and say so; never present a guessed screen.

Written to `Design/references/01-references.md` (links, notes, votes). The screenshots are third-party work: they are **not committed** (`.gitignore`: `internal_docs/Design/references/*.png`), the links are enough to fetch them again.

## Step 3 — Two or three directions

From the votes, 2-3 directions, designed with the `frontend-design` skill if it is installed ([06-questionnaire-and-stack](06-questionnaire-and-stack.md) §Optional skills) on the strongest model. Each direction:

- Name, the references it borrows from and what it takes from each.
- Palette as tokens, light and dark, with computed AA contrast; colour roles (identity, the one action colour, error/late).
- Typeface and icon set (one set, one stroke), density, radius, motion (one ease-out curve, see the `emil` skill if installed).
- **One key screen** built with it (`Design/directions/proto-<letter>.html`), rendered at 390 and 1440 px, light and dark, and every PNG opened before showing it.

The anti-AI pass runs on each key screen before the user sees it. The user picks one, often with an adjustment ("C, warmer"); the choice is a `D#`. Written to `Design/directions.md` at once, in a section **Chosen** with the user's own words and a screenshot of the approved key screen (`Design/directions/chosen-<screen>.png`, committed). Every later brief and review quotes that section as it is, never a paraphrase: a reworded choice sends reviewers back towards what was rejected.

## Step 4 — Full prototype

**4a. Coverage first, then build.** Before any screen is written, `Design/coverage.md`: one table row per screen with its fields and actions (as `data-testid`s) and its states (`state:<name>`), taken from the screen inventory, the data model or manifests, and on an existing app or prototype from every screen and action of the original. Each item gets an equivalent or a written decision to drop it. The build works against that list in one pass: scope fixed on "the three key screens" loses features, and coverage found late means rebuilding.

Then `Design/prototype.html` with the chosen direction and the contract in [01-methodology](01-methodology.md) phase 4 (`#screen-{id}`, `?bare`, `?theme`, `?state`, `data-testid`, tokens, AA). States are part of the contract: one `const ST = { screenId: ['state', ...] }` and every state reachable by `#screen-{id}?state=<name>`.
- **Sibling screens from data.** When many screens share one shell (tools, records, forms generated from a manifest), the prototype draws them with one JS template inside the HTML from an array of objects: a new screen is a new object, the shell is identical by construction and the file stays small. Unique screens are written by hand. Each block sits between `<!-- screen:<id> -->` markers so an agent reads only its part.
- Edit the prototype itself; no generator scripts kept outside it (a second agent cannot tell which copy is the source).

**4b. Render and review.**
- `node <plugin>/scripts/proto-check.mjs internal_docs/Design/prototype.html --states --sheet --coverage internal_docs/Design/coverage.md --shell <shell selectors> --siblings <ids>` does the mechanical part: every screen and state at 390 and 1440 px, light and dark; focus, target size, text size, JS errors, unique `data-testid`s, coverage against the list and the shell measured across siblings. Output is text with an exit code; builders read that, not images. It writes one contact sheet per screen (`Design/shots/sheet-*.png`, not committed) for the reviewers; a sheet nobody opened does not count.
- Two independent reviews with `design-reviewer` (strongest model), on the proto-check output, 3-4 contact sheets the caller picks (the key screens and one of each sibling family) and the HTML, with the **Chosen** section quoted: **`design`** mode (calibration against the direction, hierarchy, spacing, motion) and **`anti-ai`** mode (signs, repetition, consistency). Each finding has an ID, the screen and `data-testid`, the sign and the fix; the anti-AI review ends with a verdict: **AI look: yes / slight / no**.
- Walk the interactions too (tabs, filters, dialogs, undo), not only static screens.

**4c. Fix**, filtered against the chosen direction: a reviewer can pull it back to a generic look (tinted tiles everywhere, a new accent). Findings not applied are written with the reason in `Design/reviews/`.

**4d. Approve.** `proto-check.mjs` clean (or each failure explained), anti-AI verdict `no` or `slight` with the remaining items accepted, then the user iterates on it until they approve: the prototype stays `proposed` until then. Their comments are design findings too: if one is a kind of problem the checklist missed, the anti-AI pass runs again on every screen for that kind.

## Step 5 — Landing page (only if there is one)

A landing or marketing page can use Hallmark ([06-questionnaire-and-stack](06-questionnaire-and-stack.md) §Optional skills) as a reference to copy from, with the same direction and the same anti-AI pass. Never for the app's screens.

## Checklist (what the reviews check, besides the unslop signs)

**The UI does not repeat what is already visible.** No checklist found this; it was the main source of the AI look in practice:
- a heading that says the same as its active tab or nav item;
- a label that repeats the value of its control ("Go to" next to a month picker, "Sort by" next to "Next watering");
- a count next to a filter that already shows it;
- the same date or status twice (in the rail and in the text, in the tag and in the sentence);
- the same text button repeated on every card or row;
- a summary sentence above a list that only restates it.

**Consistency, measured** (positions from the DOM, not by eye):
- sibling screens (tabs of one item) share an identical shell: header and tab bar at the same position on every tab;
- the main navigation screens keep the same header (brand, avatar) on every screen;
- one navigation per level: no tabs plus chips plus a filter showing the same choices.

**Layout**: no empty half of the screen at 1440 px; list controls (search, sort, filter) above the list; no layout jump when switching tabs.

**Brand and coverage**: the existing name, logo and icon are there; every screen and action of the original has its equivalent or a written decision.

**Accessibility** (also checked by `proto-check.mjs`): AA contrast in both themes, targets of 44 px or more, text of 13 px or more, nothing focusable off-screen, `prefers-reduced-motion` respected, hover effects only on devices with a fine pointer.

## Short loop (a visual change after approval)

A visual change goes to the prototype first, with approval ([01-methodology](01-methodology.md) phase 4). Then, on the screens that change: `proto-check.mjs` with `--screens` and `--sheet`, open the sheets, `design-reviewer` in `anti-ai` mode, fix, user approval. No new references or directions unless the change is a redesign.

## After implementation (app pass)

At epic close ([03-execution](03-execution.md) §4, epic gate), the app is rendered on the epic's screens with the mocked API the parity tests use, at 390 and 1440 px, light and dark, and `design-reviewer` runs in `app` mode: anti-AI checklist on the real screens plus what the prototype has and the app lost (spacing, states, motion, copy). Parity tests check that the same elements exist; this pass checks that it still looks designed. Findings become stories (`Kind: bug` in the epic, or in `E00-maintenance` after it closes).

## Files

```
internal_docs/Design/
  references/  00-context.md  01-references.md  (*.png not committed)
  directions.md  directions/proto-<letter>.html  directions/chosen-<screen>.png
  coverage.md  (screens x fields/actions x states, before the build)
  prototype.html  README.md (tokens, contrast, parity matrix)
  reviews/  YYYY-MM-DD-<mode>.md   (findings, verdict, what was not applied and why)
  shots/    (proto-check output, not committed)
```
