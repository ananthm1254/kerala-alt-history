status: open
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-24 by Claude
phase: A-8 (sim/design/D8-build-phase-A.md)
depends: T-0040 merged (2026-10-24). Finalised by Claude against the merged code, 2026-10-24.

# T-0044: Channel tests from the interaction matrix, and `world check --coupling` (deep simulation A-8)

## Read this first
- The working rules of T-0035 apply. This task adds tests and a report. It changes no engine.
- Commit message: `T-0044: channel harness and coupling check`.

## Scope
- `sim/tests/test_channels.py` (new)
- `sim/tests/channels/` (new folder: one small module per matrix row tested, `c_<id>.py`)
- `sim/kerala_sim/world/check.py` (add `coupling_report(world, matrix_path)`)
- `sim/kerala_sim/world/__main__.py` (`check --coupling`)
- `sim/params/matrix_map.yaml` (new: the matrix's logical modules and channels mapped to World engine keys and state
  paths; the table below is the starting content)
- the task status line and `collab/reports/T-0044.md`

## Goal
`sim/design/interaction_matrix.csv` lists 81 cross-engine effects (column `today`: 12 `exists`, 20 `partial`, 49
`missing`). Each row marked `exists` must have a channel test:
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

## Where each row lives in the World (checked by Claude, 2026-10-24)
The matrix names logical modules (`labour`, `public_order`, `government`, `fiscal`, `power`, `prices`). These are the
World engines and state paths behind the 12 rows. Put them in `matrix_map.yaml` and use them in the tests.

| Row | From (engine: path) | To (engine: what to measure) | Kind |
|---|---|---|---|
| A01 | agriculture: `agriculture.food` (`stock_t`, `open_market_premium`) | money: `money.month` CPI | between engines |
| A05 | agriculture: `agriculture.food` (`shortfall`) | politics: its prices grievance (internal state; through `politics.unrest` if not exposed) | between engines, next month |
| D01 | drivers: `drivers.month` rubber price | commodities: `commodities.month` rubber export price | between engines |
| D02 | commodities: rubber price over base | commodities: `commodities.month` duty and fund totals (test these, not ledger posts: posts arrive with T-0041) | inside one engine |
| F03 | econ: `econ.budget` | legislature: the money bills in its result (events or proposals) | between engines |
| G03 | politics: `politics.approval` | the government-fall hazard inside politics / `politics/government.py` (A-PO-G1) | inside one engine |
| L03 | econ: `econ.politics_inputs` (educated job-seekers) | politics: its jobs grievance | between engines, annual |
| L04 | hazards: a `strike` event | hazards: `hazards.strike_mult` and the firing hazard that month | inside one engine |
| M01 | money: `money.month` CPI | politics: `politics.approval` | between engines |
| N01 | negotiations: `negotiations.resolved` | effects: `effects.facts` | between engines |
| O03 | hazards: `hazards.outcomes` with a `police_firing` | politics: its grievance next month (politics reads `~hazards.outcomes`, lagged) | between engines, next month |
| W01 | development: a hydro project completed | development: `development.month` power supply (`power_supply_mw`) | inside one engine |

- A row "inside one engine" is tested by perturbing that engine's input or state and stepping it once.
- If a measure is internal, read it from the engine object (for example its saved state), not by adding new writes:
  this task changes no engine.
- `coupling_report` uses `matrix_map.yaml` to turn each row's `via` into engine reads and writes. Then it compares
  them with the engines' declared `reads`, `writes`, `posts` and `handles`, and reports:
  - channels nobody reads;
  - reads with no matrix row;
  - rows without a test.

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
