status: open
runner: one Sonnet worker, then T-0109 in the same session; worktree C:\Users\anant\kerala-oc\T-0108, branch sn/T-0108 from main
created: 2026-11-11 by Claude

# T-0108: D15 open items 2-3, and a multi-year backtest of phases 0-2

## Goal
Close D15 section 9's open items 2 (rubber export value) and 3 (seasonal deposits), and find out whether the phase 0-2
build holds up over several years, not only 1956. Every behaviour change from **1956-01** (`_from`); 1947-55 replay bit
for bit. Commit per step; report in `collab/reports/T-0108.md` (at most 60 lines).

## Rules
- Python: `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe` (Python 3.14), from `sim/`.
  Full suite: `python -m pytest tests -q -n auto --dist loadgroup -p no:cacheprovider | tail -5`. **Always parallel,
  never single-core, never deselect the calendar test** (one known failure: `test_calendar.py::test_eligibility_follows_memberships`).
- Approved runs are read-only: read them from the main checkout's `sim/runs/` via `KSIM_RUNS` (`kerala_sim/paths.py`);
  your runs go to a scratch runs root, never `sim/runs/`. Steering: only the test fixture
  `sim/tests/fixtures/steer-1956-test.yaml` (NOT CANON); add `steer-1957-test.yaml` ... `1960` beside it if a run needs them
  (same NOT CANON header, no decisions, no elections beyond placeholders the engine requires).
- Preserve each file's line endings (no `sed -i` on CRLF files). Output through `| tail`. Do not touch `timeline/`,
  `wiki/`, `state/`, canon. New assumptions go in `sim/ENGINES.md`'s register (ids A-TR-7.., A-BK-9d..), weak if weak.
- Commit messages end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Step 1. Rubber's export value (D15 section 9 item 2)
Facts: `collab/reports/T-0103.md` lines 62, 133, 147, 175: plantations VA 11,096 lakh x rubber share; the sim's rubber
output value is about 6 times the real (Rs 5.45 crore output 1953-54; exports 6.5 crore, 21,384 t, 99.8% to India:
`research/real-kerala-india-trade-1950s.md`). The sim's GDP is larger than the real state income (A-MA8b), so compare
**shares of GDP** (real: rubber exports about 1.8% of state income), not rupees. Find where the excess comes from (the
plantation sector's split by crop, the unit value, the export share), and fix it from 1956-01 through an explicit, logged
parameter (the crop split or the unit value), not by scaling the output. The sector's total VA stays as it is unless the
error is there; say which. Test: 1956 rubber exports as a share of GDP within 1.2-2.5%; total exports still 22-30% of GDP
(if they fall below, report it; do not compensate elsewhere).

## Step 2. Seasonal deposits (item 3)
1956 deposits dip mid-year to about 3,850 lakh against 6,121 at the year end. Find the cause in the ledger flows that feed
A-BK-9b (`world/engines/money.py`): a real seasonal pattern (crop receipts, Onam) is fine if its size is plausible;
a flow posted in one month and reversed later, or a lump (annual tax, the budget's timing) is a fault. Fix faults only,
from 1956-01. Test: the monthly deposit path's swing within the year under 15% of the mean, or a documented reason.

## Step 3. Multi-year backtest (the user asked: "are we backtesting these for future years as well")
1. **Real-mode econ backtest:** `python -m kerala_sim.econ backtest` (1960-91, BT1-3, 6, 9). Compare with
   `kerala_sim/econ/REPORT_econ.md` (16 of 24 pass before D15). State which results moved and why; a fall caused by a
   D15 change is a finding to fix if clear (else report it). Refresh REPORT_econ.md with `--write` only if nothing
   got worse.
2. **World run 1956-01 to 1960-12**, 5 seeds, all D15 switches on, from the approved 1955 World with the test steering:
   per year, GDP growth, CPI, exports and imports over GDP, the import mix, money over GDP, deposits, RBK cover
   (months), reserves, notes, gov net lending and debt over GDP, poverty, and any `rbk.policy` actions (tightening,
   devaluation). Check: nothing drifts without a cause (cover running to 0 or 40 months, debt exploding, deposits
   negative, growth outside -5..+10%); the RBK rule fires sensibly if cover falls; the reserve target is approached.
   Against the real record where it exists (`research/real-trade-targets-1950s.md` section 8, the India-trade file;
   Ceylon and India only as guides: the user wants Kerala to grow richer, so shares and stability matter, not levels).
3. Make the multi-year run a repeatable command or test (a slow-marked test or `tools/` script) so each later phase is
   checked over 5 years, not one. Report the table.
Fix clear faults found here (from 1956-01, logged); anything that is a modelling choice goes to the report as a question.

## Step 4. Close
Full suite. Report: steps 1-3 results, the 5-year table, new assumptions, open questions. Then go straight on to T-0109.
