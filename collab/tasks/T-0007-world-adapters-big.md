status: open
runner: cli
model: gemini-3.8-flash-high   <!-- fallback claude-sonnet-4-6 -->
created: 2026-10-22 by Claude
depends: T-0006 merged

# T-0007: World adapters for politics, legislature and the economic engine

## Goal
Wrap the three big existing engines so the World can run a full year natively after an approved year. Proof: a
native **smoke** run of 1949 starting from the end of the approved 1947–48 batch completes and produces sensible
months. It is not canon and must be tagged `smoke`.

## Scope
- `sim/kerala_sim/world/engines/politics.py`
- `sim/kerala_sim/world/engines/legislature.py`
- `sim/kerala_sim/world/engines/econ.py`
- `sim/params/engines.yaml` (add entries)
- `sim/params/world_modes.yaml` (add `politics`, `legislature`, `econ` to the 1947–48 import row)
- `sim/tests/test_world_big.py`
- `sim/kerala_sim/world/README.md` (a section per adapter)
- `sim/kerala_sim/world/__main__.py` and `runner.py` (only to add `--from-canon`)

Do not edit anything under `sim/kerala_sim/politics/`, `legislature/`, `econ/` or `sim/periods/`; import them.

## Spec
### `econ` (cadence A, steps at kickoff)
- Owns `econ.model` (`econ.pipeline.Model`), `econ.year` (the latest annual row as a dict, from `pipeline.annual`),
  `econ.budget` (`feeds.budget_document(model, year)` as a dict), `econ.politics_inputs`
  (`feeds.politics_inputs(states, year)`).
- `init`/`handover`: `Model.new(mode="sovereign", start=1948, seed=<world stream>)` advanced to the year before the
  first native year. Record in the result `assumptions` id `A-WO2`: "the econ engine's own fiscal state is used after
  handover; canon budget files (`budget_*.json`) are compared, not imposed". Put a comparison of the canon budget
  totals against econ's in the first native month's `draws` as kind `check` (no override).
- `step` at January: `model.advance()`; update the owned paths. Other months: no-op.
- `load_canon`: nothing to set monthly; at the last canon month call `handover`.

### `politics` (cadence M; elections D/T)
- Owns `politics.world` (`PoliticalWorld`), `politics.approval`, `politics.intention` (dict party → share),
  `politics.unrest`.
- `handover`: `PoliticalWorld.load(<canon run>/politics)` for the span's run (from `CanonRun`).
- `step` monthly: `pw.step(1/12, inp, rng, auto=True, legitimacy=pw.legitimacy())` with `inp` built by a function
  `politics_inputs(world)` that maps World state to the dict the canon scripts pass. Copy the mapping from
  `sim/periods/y1947_1948.py` `pol_inputs` and `sim/periods/y1949.py` `pol_input`: growth and inflation from
  `econ.politics_inputs` (lagged read `~econ.politics_inputs`), food shock from `agriculture.food["shortfall"]`,
  union share and language status as constants registered `A-WO3` (values from the 1949 script). If a calendar item
  with `engine: elections` is due (or `pw.due(year)`), call `pw.run_election(year, rng)` and emit its result as an
  event plus a proposal (an election always stops for the user, MONTHLY.md §2).
- `load_canon`: set approval and intention from the canon indicators row (`govt_approval_pct`, `intention_*`).

### `legislature` (cadence M; sessions on calendar months)
- Owns `legislature.house` (`Legislature`).
- `handover`: `Legislature.load(<leg run>/legislature_state.json)`; if `load` needs the politics world, read
  `politics.world`.
- `step`: when the calendar's `legislature-business` item is due, `run_session(year, month, rng=rng)`; feed the
  budget with `set_fiscal(year, econ.budget)` in the budget month. Emit its events, divisions summary as
  indicators, and proposals.
- `load_canon`: emit nothing (canon events come through `canon`); keep no state until handover.

## Done when
- Test: the order puts econ before politics (or politics reads econ lagged), and legislature after politics.
- Test: import 1947-08..1948-12 then native 1949-01..1949-03 completes in a tmp folder; politics approval stays in
  [0, 100]; intention shares sum to 1 ± 1e-6; at least one legislature sitting in Feb or Mar 1949.
- Smoke run: `python -m kerala_sim.world run 1949-01 1949-12 --from-canon 1948-12 --seed 1949 --tag smoke` (add a
  `--from-canon` flag if needed: import the canon span up to that month, then go native) completes; report its run id
  and paste the first 15 lines of its `indicators.csv` in the report. **Do not compare it with the 1949 canon run or
  write any timeline text**: Claude does that.
- The full suite passes.

## Checks to run
- From `sim/`: `..\.venv\Scripts\python.exe -m pytest tests -q`

## Context to read first
- `sim/kerala_sim/world/README.md` and the T-0006 adapters (pattern)
- `sim/kerala_sim/politics/README.md`, `politics/world.py` (`step`, `run_election`, `save`, `load`)
- `sim/kerala_sim/legislature/README.md`, `legislature/engine.py` (`Legislature` public methods only)
- `sim/kerala_sim/econ/STATUS.md`, `econ/pipeline.py` (`Model.new`, `advance`, `annual`), `econ/feeds.py`
- `sim/periods/y1947_1948.py` `pol_inputs`, `sim/periods/y1949.py` `pol_input`

## Review
