status: open
runner: one Opus session, started by the user
created: 2026-11-13 by Claude (handover from the session that wrote D17)

# T-0119: Handover: finish everything open, end to end

## What the user asked (2026-11-13)
"Set me up with a prompt to give to Opus session to do the entire open things end-to-end, and to pick the recommended,
with if needed me reviewing and providing inputs after the build." Then: "You can stop here and handoff from what is
pending as well."

So: work through the list in section 2 without stopping for questions. Where a choice comes up, take the recommended
option, record it, and go on. The user reviews afterwards.

## 1. Rules
1. **Choices.** Every choice that the user would normally be asked goes into
   `collab/reviews/choices-to-review-<today>.md`: what was taken, the alternative, where it is set, how to undo it.
   The pattern is `collab/reviews/choices-to-review-2026-11-12.md`. A design's "Recommended" column is the choice.
2. **Canon stays the user's.** No edit to `timeline/`, `wiki/` or `canon/` except the page fixes of T-0120. A choice
   that would change canon (a real event that turns out differently, a new fact about the Kingdom) is written up as
   a proposal in the choices file and **not** applied.
3. **Approved years replay bit for bit** (1947 to 1956, the 1956 steering run included). Every new engine is off
   before 1957 and has its own switch.
4. **Live switches are already decided; do not go beyond them.**
   - D16 phase 5: live from 1957-01 **if** the checks of D16 section 3 pass (user, U1). Phases 6A and 6B stay off.
   - D17: everything in shadow from 1957-01. Nothing of D17 goes live in this session (the first live piece is
     commodity prices from 1958-01, after the user has seen the shadow year).
5. **Do not start the 1957 year cycle.** It is canon work the user drives.
6. **Numbers.** Change a logged assumption, never an output. Every new number gets an id in `sim/ENGINES.md`, marked
   weak where it has no source. Missing years in real series may be filled by estimate, marked grade `E` with the
   rule used (user, 2026-11-13; D17 section 4.2, A-WD13). Never present an estimate as a sourced figure.
7. **Work outside OneDrive.** Use a worktree under `C:\Users\anant\kerala-oc\` cut from **local** `main` (it is ahead
   of `origin/main` and not pushed; a checkout from origin lacks these files, so run `git merge main` first if this
   file is missing). One branch per task. When a task's checks pass, merge it into local `main` so the next task
   builds on it. Push nothing.
8. **Tests.** Full suite in parallel, never single-core: `cd sim; pytest tests -q -n auto --dist loadgroup` (about 4
   minutes), with `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe`. Baseline on
   2026-11-13: 1 failed (`test_calendar.py::test_eligibility_follows_memberships`), 1205 passed, 2 skipped.
9. **Subagents are capped** (`CLAUDE.md`): 6 Sonnet or Opus spawns a session, 4 at once; 20 Haiku. Cheapest agent
   that can do the job; `sim-validator` after each engine; every brief caps its output.
10. **Leave alone:** 15 files with uncommitted edits from an earlier session (`timeline/1893.md` to `1932.md`,
    `timeline/baseline.md`, four wiki pages, `research/real-1888-1947.md`) and the untracked scratch files. Do not
    commit, revert or sweep them into a commit; list them for the user at the end.
11. **Run until the whole list is done** (user, 2026-11-13: "The opus session should run autonomously till task
    complete"). Do not stop to ask, to report progress, or because a task is large. A long session's context is
    summarised for you and the work carries on; rely on the files, not on memory. Stop early only for a true hard
    blocker (something only the user can supply, or an action that needs their consent), and then finish every item
    the blocker does not touch before stopping.
12. **Stay resumable anyway.** Commit after each step, and after each task update `collab/BOARD.md`, the "Next
    session" line of `state/world-state.md`, and this file's section 4, so a fresh session could pick up from them.

## 2. The work, in the recommended order
| # | Task | Where it is specified | Size |
|---|---|---|---|
| 1 | **T-0114** vacant seats and the Speaker; **T-0115** the month digest keeps exposed covert items | their rows in `collab/BOARD.md` (no brief files; the rows are the specification) | small |
| 2 | **T-0113** D16 phases 5 to 7 | `collab/tasks/T-0113-d16-phases-5-7.md`, design `sim/design/D16-econ-phases-5-7.md` | the largest build |
| 3 | **T-0116** price-level review | its board row; do it with T-0113's price work, since both touch the deflator | small to medium |
| 4 | **T-0120** Canara runs to Kundapura: page fixes and one logged assumption | its board row; decision in `state/decisions.md` (2026-11-13) | small |
| 5 | **D17 housekeeping** | section 3.1 below | small |
| 6 | **D17 W1 build**: `twin_year` and `worlddelta` in shadow | section 3.2 below; D17 sections 4.2, 4.7, 5 | medium |
| 7 | **D17 W2** commodity markets, in shadow | section 3.3; D17 section 4.4 (a) | medium |
| 8 | **D17 W3** trade partners by exact hat algebra, in shadow | section 3.4; D17 section 4.4 (b) | medium |
| 9 | **D17 W4** India without Kerala: the design note D18 (proposed), then the accounting part only | D17 section 4.3 | heavy design |
| 10 | **D17 W5** event fates: the `depends_on` column, the fate engine in shadow | D17 section 4.5 | medium |
| 11 | **D17 W6, W7**: Ceylon, Pakistan, the Gulf and Britain; labour and remittances; the lighter response and promotion; all in shadow | D17 sections 4.4 (c), (d), 4.6 | large |

All eleven items are the task. Work through them in order to the end. If an item is blocked, record why in section 4
and go on to the next.

## 3. D17: checked facts and what each phase needs
Design: `sim/design/D17-world-deviation.md` (approved 2026-11-13, U1 to U7 as recommended). Read it in full once.
Prior work: `research/world-sim-prior-art.md` (from search summaries only: read a source before using its numbers).

### 3.1 Housekeeping (from the review of T-0117)
- **Where the data are.** The world record's code and small tables are merged (`sim/data/world/`,
  `sim/data/build_world_*.py`, `sim/kerala_sim/worldrecord.py`, `sim/tests/test_world_record.py`). The raw downloads
  (368 MB) and the two large tables (`country_year.csv` 36 MB, `trade_year.csv` 99 MB) exist only in the worktree
  `C:\Users\anant\kerala-oc\T-0117\sim\data\` (git-ignored). They were not copied into the main checkout because it
  is inside OneDrive. **Recommended:** move them to one stable folder outside OneDrive, make the loaders and the reader
  take that folder from one setting (an environment variable with the in-repo path as the default), and write it in
  `sim/data/SOURCES.md`. In the main checkout 8 of the 15 world-record tests skip until then.
- **Correct D17 from what W0 found** (a short note in sections 4.1 and 10.3, not a rewrite): there is no `votes`
  table (Voeten's file now holds ideal points, in `country_year` as `unga_ideal_point`); bilateral migrant stocks
  start in 1990; bilateral trade after 2014 covers only India's and Ceylon's exports to 16 partners; regime type and
  leader are absent.
- **Blocked datasets, defaults taken unless the user says otherwise** (list them in the choices file): Global Macro
  Database not used (its terms allow academic, teaching and non-profit use only); V-Dem not fetched (needs a sign-up
  form, which is the user's to fill); Archigos not used (no licence stated); Jacks's prices not fetched (needs a
  login).
- **Hazards in the tables** (full list in the Review section of `collab/tasks/T-0117-d17-w0-world-record.md`):
  `trade_year` is in **British pounds** to 2014 and US dollars after (the worker had mislabelled it; fixed at review);
  the series `pop` in `country_year` holds two units; `price_month` has no pepper after 1954, no copra after 1960
  and no cardamom.

### 3.2 W1 build
- **Inputs.** `sim/data/manual/twin_year.csv` (2,088 sourced rows, 334 series; research T-0118) and
  `sim/data/manual/twin_persons.csv` (51 offices, 29 people; a start, not a full list). Notes:
  `research/real-twin-1956-2025.md` and its `-partB`, `-partC` files. **Read the three Review sections of
  `collab/tasks/T-0118-d17-w1-twin-research.md` first**: they list what the build must handle (area codes `IN`,
  `WORLD`, `TN`, `KA` and `D569` to `D629` that are not twin areas; labels in `year` that are not years; duplicate
  keys; units and price bases that change inside a series; two printing errors to leave out; which of two
  conflicting sources to prefer).
- **Territory.** Kerala state, Kanniyakumari district, Shenkottai taluk, Dakshina Kannada and **Udupi** (inside, by
  the user's decision of 2026-11-13), and Lakshadweep.
- **Build.** A script makes `twin_year` (every series, every year from 1956): sourced values as they are; gaps
  filled by the rules of D17 section 4.2, each filled value graded `E` with its rule id. Then the `worlddelta` engine:
  it reads what the engines already publish and the twin, owns `world.delta`, runs in shadow from 1957-01, and
  nothing reads it.
- **Checks.** V1 (the twin fed in as Kerala gives zero deltas), V2 (approved runs replay), V3 (the Kerala engines in
  real mode against the twin: a report with bands, not a gate).

### 3.3 W2 commodity markets
- **First measurement** (T-0117 step 5, `sim/data/world/export_shares.csv`; upper bounds, by value, 1961-69 to
  2020-24): India's share of world exports was pepper 23% falling to 4%; tea 32% to 6%; shelled cashew 90% to 8%;
  cardamom with nutmeg and mace 37 to 44% early, then 6 to 16%; natural rubber and coconut oil about 1%.
  Kerala's share of India (T-0118 part B): pepper 89% in 1971 and 33% in 2019-20; rubber over 90%.
- **So the likely goods over the 5% line** are pepper, cashew kernels and cardamom, and coir yarn and goods (not in
  the FAOSTAT item, which is raw fibre). Tea is near the line; rubber and coconut oil are below it. Measure before
  building, as D17 says.
- **Elasticities are thin** (D17 section 4.4 (a) table). Start with a proper review by a `researcher`; where nothing
  is found, a stated range, tested by V4.

### 3.4 W3 trade partners
- The method is exact hat algebra; take the system from Costinot and Rodríguez-Clare's handbook chapter, not from
  D17's summary. `θ` = 4 (range 4 to 8).
- Convert `trade_year` to one currency first (section 3.1).
- The base-year check: the solver with no change in must give no change out, and the 1956 partner shares must be
  reproduced.

## 4. Progress (the Opus session keeps this current)
| # | Task | State | Commit | Notes |
|---|---|---|---|---|
| 1 | T-0114, T-0115 | done, merged 6e3ffe8 | 6e3ffe8 | full suite: baseline failure only |
| 2 | T-0113 | done for phase 5: merged 90c0579, **live from 1957-01** (U1 met after validator fixes A-IN-14, 14b; A-IN-13); phases 6A, 6B, 7 B-F not built | 90c0579 | collab/reports/T-0113.md; choices 21-25 |
| 3 | T-0116 | done: built OFF, proposal (choices 9) | merged | collab/reports/T-0116.md |
| 4 | T-0120 | done (c46b5ad), merged into main (a3ca250) | | baseline.md line 110 left for the user (rule 10) |
| 5 | D17 housekeeping | done, merged 8639006 | 8639006 | full suite: baseline failure only |
| 6 | D17 W1 build | done, merged 95ab68d (review fix A-WD-F6) | 95ab68d | V1, V2 pass; V3 report collab/reports/D17-W1.md |
| 7 | D17 W2 | done, merged 9004844 (shadow) | 9004844 | 6 goods; V4 4 of 12 in band; choices 26-27 |
| 8 | D17 W3 | done, merged 9004844 (shadow) | 9004844 | base year reproduced to 1e-12; choice 28 |
| 9 | D17 W4 (D18, accounting) | done: D18 proposed (ac9e54c); part A merged f05abce; part B design only | f05abce | choices 16, 17 |
| 10 | D17 W5 | done, merged 99379ad (shadow) | 99379ad | 23 conditions; 1957 replay no false forks; choices 18-20 |
| 11 | D17 W6, W7 | done, merged 31a1c0c (shadow: worldresponse, V6 locality report) | 31a1c0c | choices 29-31 |

## 5. What to hand back
At the end, one message to the user of at most 40 lines:
- what is built, merged and live, and what is in shadow;
- test counts against the baseline;
- the choices file, with the three or four choices most worth the user's eye first;
- canon proposals not applied;
- what is left, in order, and the files left alone under rule 10.

- 2026-11-13 22:50 IST pause (5-hour limit): T-0114/15, T-0116 (built, off, proposal), T-0120, D17 housekeeping merged. T-0113 builder stopped after steps 0-1 (op/T-0113, da287eb, 16edb3c; report collab/reports/T-0113.md in that worktree); next: continue it (SendMessage) with step 2, then step 3 and the five-year check, then the validator; also the 60x5 shadow proof against main.

- 2026-11-14: merged main full suite 1 failed (baseline), 1295 passed, 2 skipped.
- 2026-11-14: run complete; hand-back sent. Left open: D16 6A, 6B, 7 B-F; D18 part B; baseline.md line 110.
