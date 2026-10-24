status: open
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-24 by Claude
phase: A-8 (sim/design/D8-build-phase-A.md)
depends: T-0040 merged. **Claude finalises this spec before dispatch**

# T-0044: Channel tests from the interaction matrix, and `world check --coupling` (deep simulation A-8)

## Read this first
- The working rules of T-0035 apply. This task adds tests and a report. It changes no engine.
- Commit message: `T-0044: channel harness and coupling check`.

## Scope
- `sim/tests/test_channels.py` (new)
- `sim/tests/channels/` (new folder: one small module per matrix row tested, `c_<id>.py`)
- `sim/kerala_sim/world/check.py` (add `coupling_report(world, matrix_path)`)
- `sim/kerala_sim/world/__main__.py` (`check --coupling`)
- the task status line and `collab/reports/T-0044.md`

## Goal
`sim/design/interaction_matrix.csv` lists 68 cross-engine effects. Each row marked `exists` must have a channel test:
1. Build a World with the rows' two engines (and what they need) at a stated month.
2. Perturb the `from` side by a stated amount.
3. Assert the `to` side moves with the row's `sign`.

`world check --coupling` reports, for a saved World:
- channels with no reader;
- reads with no matrix row;
- rows without a test.

## The 12 `exists` rows and their perturbations
| Row | Perturbation | Assertion |
|---|---|---|
| A01 | rice stock −30% | open-market premium and CPI up |
| A05 | food shortfall +0.1 | the prices grievance for every group up next month |
| D01 | rubber price +20% | commodities' rubber export price up |
| D02 | rubber price above the base | duty and the fund up |
| F03 | the budget | the legislature's money bills appear |
| G03 | approval −0.1 | the fall hazard up |
| L04 | a strike fired | the firing hazard multiplier ×2 that month |
| M01 | CPI +10% | approval down (sign only) |
| N01 | a K7 outcome with a fact effect | the fact visible in `effects.facts` |
| O03 | a firing | grievance up next month |
| W01 | a hydro project completed | the power capacity up |
| L03 | educated job-seeker rate +5 points | the jobs grievance up (the annual econ feed) |

Read the CSV for the full list. If a row cannot be tested with the existing engines, write
`UNTESTABLE: <id> <reason>`.

## Tests
- `test_channels.py` is parametrised over the rows with a module in `tests/channels/`.
- Each module exposes `build(tmp_path) -> (world, perturb, measure, expected_sign)`.

## Done when
- Every `exists` row has a passing test or an `UNTESTABLE` line.
- `world check --coupling` runs on `runs/world-1951-03_1951-12-month-1951-s1951/world_approved` and the report is
  attached.

## Context
- `sim/design/D4-interaction-matrix.md`, `interaction_matrix.csv`
- `sim/kerala_sim/world/check.py`
- The engines named in the 12 rows

## Review
<!-- Claude fills this in -->
