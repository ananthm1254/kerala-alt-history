status: reviewed
runner: Claude (inline; one subagent spawn was left, so the test was written directly)
created: 2026-10-25 by Claude
phase: A, end of phase test (the user, 2026-10-25: "After completing the current implementation, test it out on the 1949-51 years
which have already been simulated on older engines")
depends: T-0043 and T-0048 merged

# T-0049: Test the phase A engines on 1949–51 against the approved older-engine runs

## Read this first
- **Test and report only.** This task changes no engine, parameter or approved run. It writes:
  - `sim/backtests/bt_phaseA_1949_51.py` (new);
  - `sim/backtests/REPORT_phaseA_1949_51.md` (new, written by the script);
  - `sim/tests/test_phaseA_1949_51.py` (new: a fast smoke test only);
  - the task status line and `collab/reports/T-0049.md`.
- Runs go to a temporary folder. Point `kerala_sim.paths.RUNS` at it, as `tests/test_world_steer.py` does. Never write under
  `sim/runs/`.
- Use `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe` as the interpreter, from `sim/` with
  `PYTHONPATH=.`.
- If something cannot be done as written, put `BLOCKED: <reason>` at the top of the report and stop.
- **Do not fudge.** A difference is reported with its size and its likely cause. It is never tuned away.

## What exists (approved older-engine runs)
- `runs/world-1947-08_1951-02-month-1950-s1950`: approved 2026-10-22.
  - Months 1947-08..1949-12 are canon imports; 1950-01..1951-02 are native.
  - It was made with the engine set of that day, listed in its `inputs.yaml`.
  - Engines changed after it: params, development, ledger, econ_m, demography, contract v2. So a fresh run is **not
    expected to match it**.
- `runs/world-1951-03_1951-12-month-1951-s1951`: approved 2026-10-23. It ran from the saved 1950 World. The parity test
  (`tests/test_parity_1951.py`) shows today's engines reproduce it exactly from that World.

## The three parts of the backtest
**Part 1: exact replay of 1951 (canon-facing parity plus the new engines' outputs).**
- Replay 1951-03..1951-12 from the saved 1950 World, as `tests/test_parity_1951.py` `replay_1951()` does.
- Assert the canon-facing parity once more.
- Collect, per month:
  - **ledger** (native): the invariants passed; the I-3 gaps per institution; the ledger's stabilisation fund against
    `commodities`; `gov_debt_ext` against the development kit's loans;
  - **econ_m** (shadow): the month's output and incomes by sector; the posts;
  - **demography** (shadow, late start, A-DM2-10): division × group totals; CBR and CDR; offsets; clashes.

**Part 2: a fresh run of 1947-08..1951-02 with today's engines, compared with the approved 1950 run.**
- `runner.make_world(seed=1950)`, then `runner.run(w, "1947-08", "1951-02", canon_source=CanonSource())`, as
  `periods/y1950.py` `ensemble()` does for one seed. Copy `eco.WPI_ANCHORS` before the run and restore it afterwards, as
  that function does.
- Compare every indicator, month by month, with the approved run's `months.json`. Report:
  - the share of identical values;
  - for each indicator that differs: the first month it differs, the largest relative difference, and the engine that
    owns it (indicator name prefixes, or `record["by_engine"]`);
  - the events, draws and proposals that differ (counts by kind).
- Then list the likely cause of each difference, from `git log` of the owning engine since 2026-10-22. Commit ids and
  one line each. These are **explanations**, not fixes.
- Collect the same new-engine outputs as Part 1, but for the proper conditioned start. Demography runs from 1949-01
  with the 1949 anchors:
  - the offsets for 1949, 1950 and 1951 (only to Feb 1951 here);
  - the January division × group totals against canon;
  - econ_m for 1950;
  - the ledger, which opens only at its first sheet, 1951-03, so it is inactive here (say so).

**Part 3: the new engines against the old ones, 1949–51.**
- **Demography v2 against the legacy `population` engine:**
  - January totals by division × group (should be exact in conditioned years);
  - births and deaths;
  - the 1952 jump, from T-0043's own figures if Part 2 does not reach 1952;
  - the 1951 age-sex shape against the census 1951 shape in `kerala_census_age.csv` (a real-world check: the
    alternate canon has a higher CBR, so expect more children: say how many more);
  - the share living in towns and cities against `towns_1951.csv` (Part 1 or 2 at 1951-03).
- **econ_m against econ (annual):**
  - for 1950 and 1951, the sum of the posted months against econ's year, per flow (I-6), noting the January that is
    never posted (F5);
  - the seasonal output shape of `rice_food`.
- **Ledger:**
  - months checked, invariant failures (should be 0);
  - the I-3 gap by institution, monthly and in total;
  - the fund and external debt checks;
  - the rice account against agriculture.
- **Coupling report:** `world check --coupling` on the Part 1 World; give the counts.
- **Run times** of Parts 1 and 2.

## The report: `sim/backtests/REPORT_phaseA_1949_51.md`
- **A summary up front**, with numbers:
  - parity 1951 holds or not;
  - Part 2's match share and its main differences with their causes;
  - the demography offsets and clashes;
  - the I-6 result;
  - ledger invariant passes and the I-3 gaps;
  - anything that looks wrong.
- **Then a section per part, with tables.** Every number in it comes from the run. Write it with `generate_report()` as
  `backtests/bt_cohort.py` does.
- Keep it under about 250 lines. Put long per-indicator lists in a CSV next to the report
  (`REPORT_phaseA_1949_51_indicators.csv`).

## The smoke test: `sim/tests/test_phaseA_1949_51.py`
`test_phaseA_backtest_quick()` runs Part 1 only for 1951-03..1951-05 and asserts:
- the ledger checks pass;
- demography totals are finite;
- econ_m posted in at least two months.

It must take under 60 seconds.

## Done when
- `python backtests/bt_phaseA_1949_51.py` writes the report and the CSV.
- The smoke test, `tests/test_parity_1951.py` and the full suite pass.
- `collab/reports/T-0049.md` gives what was run, the times, and the summary.
- Commit message: `T-0049: phase A test on 1949-51 against the approved runs`.

## Review
Claude, 2026-10-25. Done inline; see `collab/reports/T-0049.md`. Deviations from the spec:
- **The smoke test's econ_m check** uses a fresh run to 1950-03, because econ_m is inactive on the replay path (finding 1
  in the report).
- **Runs are not redirected to a temporary folder.** `y1951.load_world` reads the approved World from `paths.RUNS`. The
  script never calls `write_run`, so nothing is written under `sim/runs/`.
- **The age-shape check** uses Part 2 at 1 January 1951. Part 1 starts from the census shape itself (A-DM2-1), so
  comparing there would be circular.
