status: open
runner: subagent (Sonnet), one long session, step by step; worktree C:\Users\anant\kerala-oc\T-0104, branch sn/T-0104
created: 2026-11-11 by Claude

# T-0104: Finish D15 phase 1, with the framework review's X3 and R1 built once for both

## Goal
Close the open items of D15 phase 1 (board row T-0102) and build the two framework-review items they depend on, so
nothing is built twice (D15 section 8). Every behaviour change starts **1956-01** (a `_from` parameter); 1947-55
replay bit for bit. Work in order; **after each step: targeted tests, commit, a short part in
`collab/reports/T-0104.md`, then go straight on to the next step** (no need to wait) unless the step says stop.

## Rules
- Python: `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe`, run from `sim/` of
  your worktree. Full suite: `python -m pytest tests -q -n auto --dist loadgroup -p no:cacheprovider | tail -5`; one
  known failure (`test_calendar.py::test_eligibility_follows_memberships`). Run it at the end of steps 1, 3 and 5.
- Output through `| tail` / `| head`. Never print a whole data file or `months.json`; extract with a snippet.
- Approved runs (`sim/runs/world-195*-steer-s195*`) are read-only. The 1955 approved World:
  `sim/runs/world-1955-01_1955-12-steer-s1955/world_approved`. Runs from your checks go to a scratch runs root (an
  env var or argument the CLI already has; find it in `kerala_sim/paths.py`), never into `sim/runs/`.
- 1956 has no steering file, so a 1956 run halts in January on the unset election. For checks only, write a scratch
  steering file under `collab/scratch/T-0104/` that copies `sim/steer/1955.yaml`'s structure with the minimum to run
  1956-01 to 1956-12 (a placeholder for the election, marked NOT CANON). Never put it in `sim/steer/`.
- Each new assumption gets a row in `sim/ENGINES.md`'s assumption register (ids given below), marked weak if it is.
- Do not touch: `timeline/`, `wiki/`, `state/`, canon, the approved runs.

## Step 0. `world impact` (framework review X3)
`python -m kerala_sim.world impact --from <approved World folder> --months 1956-01 1956-12 --seeds N
 --steer <file> --override <params file>=<yaml snippet or file> | --ref <git ref>`:
runs N seeds from the World twice (baseline and changed, same seeds), and prints a table: for each headline indicator
(GDP, growth, CPI, poverty, Gini, unemployment, reserves, cover, notes, exports, imports, gov net lending, bank
deposits, CPK vote share, approval), the mean difference and that difference over the spread across seeds, grouped
by the engine that publishes it. Reuse `cmd_diff` (`kerala_sim/world/__main__.py` 138) and the existing ensemble
code rather than writing new runners. `--override` is enough for this task; `--ref` (a git worktree checkout) only if
it is cheap. A test on a two-month span with 2 seeds. Report: the table for "no change" (all differences zero).

## Step 1. One replay store for econ; the cross-year reload test (framework review R1 option a, R1.2, R2.2)
Facts: `world/engines/econ.py` — `save`/`load` (369-389) keep only `crop_ratio.json`; `_ensure_model` (63-98)
rebuilds from 1948 after a load; `_labour_from_demography` (233-288) puts year Y's inputs in
`model.ext_labour[Y]` only, and `econ.check["labour"]` holds only the latest year. Each approved World
1952-55 has its own year's `econ.check.labour` (see `collab/reviews/framework-review-2026-11/check_econ_rebuild.py`
lines 30-65 for how to read them).
1. `econ` saves `replay.json`: `{year: {"crop_ratio": ..., "ext_labour": {...}}}` and, from step 3 on, the debt
   (and in T-0105 the reserves) the year closed with. `crop_ratio.json` is still read when present (old Worlds).
   On rebuild, `_ensure_model` sets `model.ext_labour` and `crop_ratio` from the store before advancing.
2. Seed the store once for 1952-55: a tool `tools/econ_replay_seed.py` reads the four approved Worlds'
   `econ.check.labour` and writes the entries; the seeded file is a param (`sim/params/econ_replay_1952_1955.json`)
   that `load` merges when the World's own store lacks those years.
3. Switch: `replay_inputs_from: 1956` in `params/world_adapters.yaml` (econ block): a model planned for a year at or
   after it replays the stored inputs; earlier years unchanged. **A-EC-G8** (the R1 fix; canon note: approved
   1953-55 growth figures are not restated; the user decides the page note).
4. Tests: (a) the cross-year reload test: load the 1955 approved World, make the January 1956 plan, assert the
   rebuilt 1955 `econ.year` equals the saved one (GDP to 1e-6 relative; the review measured 541.04 against 540.90
   before the fix); (b) Jan-Feb 1956 run straight through after Dec 1955 against the same with a save and load
   between: identical months (use the scratch steering). Report the 1955 base before and after, and the step 0 table
   for January-June 1956 (5 seeds) with the switch on against off.

## Step 2. The budget items (T-0097 parts 3-4; read `collab/reports/T-0097.md` sections 3-4 only)
1. Interest: posted 73.7 against the budget's 28 for 1955. Government posts `interest:market_loans` and
   `interest:ways_means` (`world/engines/government.py` 478-491); econ's budget has its own interest line from its
   debt. Establish whether the same debt's interest is paid twice (once as a post, once inside econ's budget or its
   `other_tr`), and where the 45.7 excess comes from.
2. The 150.1 of budget spending with no post (wages + purchases + transfers posted 2,833.9 against 2,984): find which
   heads are not posted (the Dev Fund recap 100 is posted gov to gov; the rest is not established).
3. The 1955 budget deficit quoted as 265 in D15 section 2 against 55 in the saved state: find which figure is which
   measure (overall vs revenue, before/after the Fund) and say so.
Fix only what is a clear double count or omission, from 1956-01, with an assumption **A-FL-4**; anything that is a
modelling choice goes in the report as a question for Claude. **Stop here and report** (the debt step depends on it).

## Step 3. Public debt from the ledger (D15 phase 1 item 7; user decision 2026-11-10: debt switches at 1956-01)
After step 2's answer is reviewed (Claude will message you): econ's fiscal debt (`fs.debt`, `pipeline.py` 216, 303)
is set at each close from 1956 to the ledger's government domestic debt (`ledger_gov_debt_dom` / the ledger balance;
2,418 lakh against econ's 958 at end-1955), so next year's interest and the debt ratio follow the ledger; interest
then has one owner (as step 2 decides). The value is saved in the replay store. `params/stock_owners.yaml`: owner of
`gov_debt_dom` becomes the ledger from 1956. **A-FL-5.** Test: the debt econ plans 1957 with equals the ledger's at
end-1956 (scratch run); the reload test still passes.

## Step 4. Bank deposits from the ledger's flows (D15 phase 1 item 6; retires A-BK-9 from 1956)
`world/engines/money.py` 253-256: from 1956-01 the deposit base moves by the ledger's monthly *change* in household
and firm deposits (not its level: 8,452 against 6,652 would be a 27% jump), keeping the money engine's own level as
the base at December 1955. **A-BK-9b.** Test: Jan-Jun 1956 deposits follow the posted flows; 1955 unchanged; the
step 0 table on money, CPI and bank loans.

## Step 5. Close
Full suite. `collab/reports/T-0104.md` final part: what moved in 1956 (the step 0 table, all steps on against all off,
10 seeds, 1956-01 to 1956-12 with the scratch steering), the new gates (for the review's R5 registry), open questions.
The treasury's notes (T-0102 item 1) are not in this task: they go with the reserves closure in T-0105.

## Review
(Claude)
