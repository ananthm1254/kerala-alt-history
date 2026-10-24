status: open
runner: cli
model: gemini-3.8-flash-high   <!-- Sonnet only if Gemini fails review (agy usage limits, 2026-10-24) -->
created: 2026-10-24 by Claude
phase: A-7 (sim/design/D8-build-phase-A.md)
depends: T-0040 and T-0041 merged. **Claude finalises this spec against the merged code before dispatch**; a
`sim-validator` review follows the merge

# T-0045: Econ split into plan and close, with the monthly block `econ_m` (deep simulation A-7)

## Read this first
- The working rules of T-0035 apply.
- **Hard constraints:**
  - (a) **Annual parity.** With no monthly shocks and flat seasonality, `plan(y)` + 12 × `econ_m` + `close(y)`
    reproduces `Model.advance()` for every year 1949–1960 (sovereign mode, the approved seeds) to 1e-9 relative on
    every EconState field.
  - (b) **World parity.** `econ_m` is `enabled: true` but in `shadow` in every year, until Claude promotes it in
    phase B. `tests/test_parity_1951.py` passes.
- Commit message: `T-0045: econ plan/close and the monthly block`.

## Scope
- `sim/kerala_sim/econ/pipeline.py` (`Model.plan`, `Model.close`; `advance` becomes plan + flat months + close)
- `sim/kerala_sim/econ/monthly.py` (new: the arithmetic of the monthly block, pure functions)
- `sim/kerala_sim/world/engines/econ_m.py` (new; phase `market`; key `econ_m`)
- `sim/kerala_sim/world/engines/econ.py` (call plan at January and close at December when `econ_m` is native;
  otherwise as today)
- `sim/params/econ_monthly.yaml` (new: seasonal profiles by sector, all flat at first except the crop sectors, which
  come from the agriculture calendar; A-EM1 smoothing)
- `sim/params/engines.yaml`, `world_modes.yaml`, `schema.yaml` (lines for `econ_m`)
- `sim/tests/test_econ_plan_close.py` (new)
- the task status line and `collab/reports/T-0045.md`

## Goal
Build `sim/design/D2-ledger.md` §6:
- **plan** at January: capacity, trend prices, the expected budget;
- **twelve monthly steps**:
  - utilisation = seasonal × power × labour days × damage × demand;
  - output = Y*/12 × utilisation;
  - incomes and spending are posted to the ledger;
  - prices: tradables from border prices, non-tradables from demand over capacity;
  - imports close the goods market;
- **close** at December: the year's SAM and stock-flow checks from the realised months, then factor movement and
  investment for next year.

All the multipliers are 1.0 in this task (no events feed them yet). Phase B tasks wire them.

## Tests
```python
def test_plan_close_equals_advance():   # constraint (a), 1949-1960
def test_month_sums_equal_year():       # invariant I-6: sum of 12 months of output, incomes, taxes == close's year
def test_utilisation_cut():             # a 10% labour-day cut in one sector-month lowers that month's output by 10%
                                        # and the year's by about 10/12% (shape test, not canon)
def test_shadow_parity():               # constraint (b)
```

## Done when
- The tests pass, the full suite passes, the parity tests pass, and `backtests/run_all.py` econ results are
  unchanged (attach the before and after counts).

## Context
- `sim/design/D2-ledger.md` §6
- `sim/kerala_sim/econ/pipeline.py` (`Model.advance`), `production.py`, `fiscal.py`, `external.py`, `accounts.py`
- `sim/kerala_sim/econ/STATUS.md`
- `sim/kerala_sim/world/engines/econ.py`

## Review
<!-- Claude fills this in -->
