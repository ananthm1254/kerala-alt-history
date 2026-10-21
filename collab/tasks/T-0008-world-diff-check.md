status: open
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude
depends: T-0005 merged (can run in parallel with T-0006/T-0007: disjoint files)

# T-0008: World tools: run diff and consistency check v0

## Goal
Two tools Claude uses to review every re-run: a diff between two runs, and a consistency check of one run
(`sim/BUILD-PLAN.md` §5, P0).

## Scope
- `sim/kerala_sim/world/diff.py`
- `sim/kerala_sim/world/check.py`
- `sim/params/checks.yaml`
- `sim/kerala_sim/world/__main__.py` (add the `diff` and `check` subcommands only)
- `sim/tests/test_world_tools.py`

## Spec
### diff.py
`diff(run_a, run_b, tol=1e-9) -> dict` over two run folders that each have `months.json` and `indicators.csv` (canon
`month-*` runs and `world-*` runs both qualify): months present in one only; per month, indicators that differ beyond
`tol` (value a, value b); events added or removed (match on y, m, day, section, text); draws whose `fired` or `draw`
differ. `python -m kerala_sim.world diff A B [--tol 1e-6]` prints a markdown report and writes `diff_<B>.md` into B's
folder. Also accept B's `shadow/<key>/months.json` via `--shadow key`, listing shadow events as additions.

### check.py and `sim/params/checks.yaml`
Rules as data, each `{id, kind, ...}`; v0 kinds:
- `continuity`: an indicator's month-to-month change stays inside a bound (e.g. `population_m` |Δ| < 1% a month;
  `cpi_1939_100` |Δ| < 25%);
- `range`: an indicator within [lo, hi] (approval 0–100; shares 0–1);
- `sum`: listed columns sum to a value ± tol (intention shares);
- `agree`: two state paths or columns agree within a tolerance (population from `population.total` vs
  `demography`/`econ` population when present; skip if absent);
- `registry`: no office held by a person whose death date is before the month (read `state/registries/offices.yaml`
  and the run's `registry` updates; read-only).
`check(run) -> list[dict]` with rule id, month, values, message. `python -m kerala_sim.world check RUN` prints them
and writes `check.md` into the run folder. Exit code 1 when any rule of severity `error` fails.

## Done when
- Tests: the diff of a canon run with itself is empty; a copy with one indicator changed shows exactly that change;
  a copy with one event removed shows it; each check kind fires on a planted violation and passes on clean data.
- `check` on `sim/runs/month-1947-1948-s1948` runs; report its output (failures there are findings, not bugs: report
  them, do not change the canon run).
- The full suite passes.

## Checks to run
- From `sim/`: `..\.venv\Scripts\python.exe -m pytest tests -q`

## Context to read first
- `sim/kerala_sim/world/README.md`, `canon.py`
- `sim/runs/month-1947-1948-s1948/indicators.csv` (head), `months.json` (two months)
- `state/registries/offices.yaml` (read-only)

## Review
