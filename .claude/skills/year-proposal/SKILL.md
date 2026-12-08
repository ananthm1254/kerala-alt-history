---
name: year-proposal
description: Write a year's proposal part 1 for the user in timeline/YYYY/_year.md — read the kickoff and preview ensembles, the real-world file, open storylines and the law in force; set out the shape of the year, what the ensembles show (with the budget, Annual Plan and financing from the preview), which links and levers go live and when, the halts of the year, each decision point with options, evidence and a recommendation (or "decide at the halt"), premises carried forward, faults found, and what happens after approval. Use in phase 2 of the year cycle (skill simulate), or for a mid-year decision.
---

# The year proposal

The user decides canon from this page, so it must be short to scan, honest about the evidence, and complete: anything not decided here or
at a halt is decided by an engine draw. Since 1959 the year has halts (skill simulate), so the proposal carries only what must be fixed
**before** the run; a question that needs the run's own months goes to its halt. Models: `timeline/1959/_year.md` (proposal part 1) and
`timeline/1958/_year.md`. House style: `canon/style-guide.md`. The 1952-58 version is in `collab/archive/skills-pre-1960/`.

## Inputs
- **First:** `python tools/audit_year_levers.py YYYY` (from the repo root): every pre-dated change in the year and next January.
- The kickoff ensemble (`sim/runs/kickoff-YYYY-sYYYY`): indicator bands.
- The preview (`sim/runs/_pYYYY_preview`): the government agent's choices and frequencies, the senate, the next election, and, from
  `digest_seeds.json`, the **budget path, the deficits, the financing mix and the Reserve Bank** (`deficits`, `financing_mix`, `rbk`)
  until build B7 puts them into `world propose`.
- `python -m kerala_sim.world propose YYYY` for the generated section (from 1962 on Core v3: `python -m kerala_sim.core_v3.year propose YYYY`, skill simulate).
- `research/real/YYYY.md`: its correlation table and open questions.
- `state/storylines.md`, the world-state "State at 1 January", `state/decisions.md` (user directions), `canon/long-range-outline.md`.
- **The law in force:** the Acts register and the timeline for any Act the year might touch; the dated changes in
  `sim/policy/params/*.yaml` for any lever; the D-notes for decisions already taken (do not reopen one: 1959's delimitation).
- Menus whose draws fall due (negotiations engine) and scheduled news.
- `collab/BUILDS-BEFORE-YYYY.md`: what the build session finished, so the proposal can use it.
- **From 1964: Gemini's answer to the open pack** (`gemini-narrative/YYYY-open-resp.md`) and Claude's map of it
  (`collab/YYYY-gemini-map.md`; `../simulate/gemini-narrative.md`). Its storyline frames "The shape of the year" (credited to Gemini);
  each of its Acts and decisions becomes a lettered decision, Gemini's option first and labelled, with Claude's alternative where the
  data argue for one, the route and a recommendation. The engine's flags (A27) are decisions too. Claude writes no storyline of its own;
  where Gemini is silent on something the year needs (a due election, a scheduled Act), say so and offer the engine default.

## Reading the ensembles
- **From 1962 (v3 with Rust):** read the economy, the budget preview (from the Rust Treasury) and the trade path from the plain run
  `lookahead YYYY --to YYYY-12` (shocks off, the canon basis), and politics from the kickoff bands; see `../simulate/v3-rust-notes.md`
  for the ensemble bias, the revenue basis and the weak levers to flag in section G.
- **Bands, never one seed.** Give probabilities.
- **The economy barely varies between seeds** (C3): read politics and draws from the bands, the economy from one run, and say so.
- Flag a result that looks wrong as a fault (section G), not as a finding.

## Sections (letter them; the user answers by letter and option)
1. **Header:** written by and when; the approval line, filled in later.
2. **The shape of the year:** home and abroad, about 8 lines.
3. **Where the evidence comes from:** run ids and seeds, the steering-file draft, the research file's status.
4. **A. What the ensembles show (not canon):** approval, vote intention, prices, poverty, reserves and cover, the budget and the Annual
   Plan with its financing, the risks with probabilities, the agent's likely choices.
5. **Links and levers in force:** from `python tools/lever_index.py --run <last year's run> --links --month YYYY-01` and the reference
   `.claude/skills/simulate/levers-and-links.md`: which links are live, which go live this year and from which month (a change of date is
   a decision: offer it, with what the D42 backtests say it does), which stay off and why; and the main levers' values in force (Plan,
   taxes, ration, wages) that the year's decisions start from.
6. **The halts of the year:** June with the budget session (no spring or winter session halts, user 2026-11-22), any campaign; the user's role in the House (offer minister, Leader of the House or
   Speaker); whether the run is autonomous (recommend not: major draws halt).
7. **B, C, D, …: decisions.** For each: the question; options (a), (b), (c) with evidence (an ensemble figure, a real precedent, a
   source); **Recommended**, with a one-line reason; what the engine does with each option (pin, set_param, force, menu, shock,
   build). An option may be **"(x) decide at the halt"**, naming the halt, when the answer needs the run's own months (the budget, a
   session's programme, a report due mid-year). Group by domain: plan and economy, food and money, the House, language and the border,
   foreign menus, sport and culture.
8. **Premises and open points** carried from earlier years.
   **Dated Kingdom decisions:** the OPEN rows of `python tools/audit_year_levers.py YYYY` (the RBK's rates, the ration price and size,
   outlays, works the lever table dates from the real record). Each one is a lettered decision: take the real step, hold it, or change it.
   The steer settles every row (user, 2026-12-07: none is automatic).
9. **G. Faults found while preparing it** (method, not canon): fixed (assumption ids) or queued (the next builds file).
10. **H. Scheduled events that need no decision.**
11. **I. After approval:** the steer (non-autonomous, parliament block, `stop_at`), the run.

## Rules
- Each decision is answerable in one word ("B1 (a)"); offer "approve as recommended" for the whole page.
- Every ◆ (alternate) event or policy has a cause the reader can follow.
- A real fact the research tags `[?]` is marked as uncertain.
- **No builds are promised for this year.** A decision that needs one is either deferred, taken on paper with its effect from a later
  date, or sent to next year's builds file; say which.
- When the user answers: copy the decisions into `state/decisions.md`; set the steering file's `proposals`, `directives`, `shocks` and
  `decisions` with `status: approved`; switch `autonomy.autonomous` to false and add the `parliament` block and `stop_at` only now (the
  draft stayed autonomous for the ensembles); add the approval line to the header.
- **Mid-year decisions** use the halt card (skill simulate), not this page.
