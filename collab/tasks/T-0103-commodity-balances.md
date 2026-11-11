status: open
runner: subagent (Sonnet), one long session, step by step
created: 2026-11-10 by Claude

# T-0103: Commodity balances (D15 phase 2, part 1): what each traded good's balance is today, then a read-only build

## Goal
D15 phase 2 replaces "imports = whatever absorption leaves over" with a balance per traded good:
**output + imports = home use + exports**. Before any behaviour changes, the simulation must be able to *state* those
balances from what the engines already compute, and show where they do not close. This task is done in steps in one
worker session. **Stop after each step, commit, and report back; wait for the go-ahead before the next step.**
Nothing here changes any engine's behaviour or any figure before or after 1956.

## Rules for the whole task
- Work only on the current branch of this worktree. Never print a whole data file: list keys, then extract with a
  short snippet. Command output through `| tail` or `| head`.
- Python: `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe`, run from `sim/`.
- Data for 1955 (read-only): `C:/Users/anant/OneDrive/Documents/Claude/kerala-alt-history/sim/runs/world-1955-01_1955-12-steer-s1955/`
  (`months.json`: `{"1955-01": {"posts": [...], "indicators": {...}}}`; `world/world.json`: `state.<engine>`).
- State only what code and data show. Mark anything else "not established". Do not invent real-world figures;
  real targets are in `research/real-trade-targets-1950s.md` section 9 only (read that section if needed).
- A weak assumption you must make gets an id `A-CB<n>`, one line, marked weak, in the report.

## Step 1 (read-only): the inventory. Output: `collab/reports/T-0103.md`, part 1, at most 120 lines
Read: `sim/kerala_sim/econ/external.py` (whole, 205 lines); in `sim/kerala_sim/world/engines/econ_m.py` only the
code that builds the `export`, `import` and remittance posts (grep `"kind"`); `sim/params/households.yaml` keys
`goods` and `goods_to_sector`; the top-level keys of `sim/params/econ_io.yaml` and its sector list; in
`sim/kerala_sim/world/engines/agriculture.py` lines 205–245 (rice supply and imports); the indicator names of
`plantations` and `commodities` in `months.json` (list keys by prefix; do not read those engines).

Produce for the calendar year 1955:
1. **The goods list** phase 2 should use: export goods and import goods (D15 names: rubber, tea, coffee, pepper,
   cardamom, coir, cashew, fish, timber, mineral sands; rice, other food, cloth, fuel, machinery, intermediates),
   and for each which export line (`ExternalCal` commodity index), sector, household basket good and physical
   engine indicator it maps to. Say where no mapping exists.
2. **A table, one row per good, Rs lakh for 1955**: output, imports, home use (households / intermediate /
   investment / government apart where known), exports, and the residual output + imports − home use − exports.
   Give the source of each cell (post kind, indicator, or state key); a cell with no source is "none".
3. **The totals**: exports and imports as posted, their share of 1955 GDP, the trade balance; against Ceylon's
   ranges in the research file's section 9.
4. **What is missing** for a full balance, as a short list (for example: no import split by good; exports are a
   share of value added, not output less home use).
Commit (`git add collab/reports/T-0103.md` only), message `T-0103 step 1: commodity balance inventory`. Report back
in at most 15 lines. **Stop.**

## Step 2 (build, read-only for the simulation): sent after step 1 is reviewed
A pure module `sim/kerala_sim/world/balances.py` (`year_balances(...)`, `month_balances(...)`) that builds the
step 1 table from a month's posts and indicators, with the goods map in a new `sim/params/commodity_balances.yaml`;
the `accounts` engine reports `bal_*` indicators from 1956-01 (native), nothing reads them; tests in
`sim/tests/test_t0103_balances.py`; `tools/year_annual.py` prints the table. The exact scope is sent with the
go-ahead.

## Step 3 (read-only): two unexplained budget items from `collab/reports/T-0097.md`
Government interest posted in 1955 is 73.7 against 28 in the saved budget, and about Rs 150 lakh of budget
spending (wages, purchases, transfers) has no post. Find the cause of each (read T-0097's parts 3 and 4, then only
the code it points to) and add a part 3 to the report. Sent after step 2.

## Review
