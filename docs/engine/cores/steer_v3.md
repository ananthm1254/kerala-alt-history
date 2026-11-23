# Steer adapter (sim/kerala_sim/core_v3/steer_v3.py)

**Switch:** none (called by `year.apply_steer` and `rerun_1961`). **V3 numbers:** V3-75. **Design source:** `collab/core-v3/BRIEF.md`
section 13 (the 1961 rerun).

## Purpose
Read a year's steering file (`sim/steer/YYYY.yaml`, the main checkout, read only) and apply what v3 supports on a named path, reporting
every item as applied, mapped, dropped or not supported.

## Model
Ad hoc rules: a table from steer item kinds to v3 levers and core calls. There is no economic model here.

## State it keeps
`state.hist["steer_done"]` (through `year.py`): the ids already applied.

## How it works
`load(year)` reads the YAML. `apply(sim, steer, path, budget)` goes through it:
1. `directives` with `set_param`: if the name is a v3 lever, `levers.set(name, value, from)`. Otherwise the item is "not supported".
   `forbid` goes to the government core's menu.
2. The ration directives (`food.ration.reprice_months`, `subsidy_mode`, `subsidy_rs`): only cost recovery (mode 1 at Rs 0) maps, to
   `ration.cost_recovery` = 1 from that month.
3. `shocks`: `pinned_bill` goes to the legislature core (introduce, pass_by, effects; effects on v3 levers act from assent, others are
   listed as held). `event` goes to the politics core as an opinion event (`pol.steer_events`).
4. `cabinet` entries go to the legislature core (they apply if the member sits for a governing party).
5. `elections` go to the politics core (`set_elections`).
6. `parliament` sessions sit on the kernel's calendar. `parliament.role` has no v3 effect. `autonomy.stop_at` is replaced by the year
   adapter's halts.
7. Other top-level keys (budget pins, credits, the catalogue's `force`) are "not supported", unless `BUDGETS` maps the year's accepted
   budget onto levers. Only 1961 is mapped: `tax.sales.rate` 0.05 and the Plan ratio from 1961-07.
8. Path `recommended` drops the items in `DROP` (for 1961: the households tax link the user took at halt 2). Path `approved` keeps
   everything.

## Inputs
The steer file, `sim.levers`, the politics, legislature and government cores.

## Outputs
A list of rows `{id, kind, status, how}`, written by `year.py` into the run's `inputs.yaml`.

## Levers
None of its own; it sets any v3 lever named by a `set_param`.

## Calibration and data
None.

## Tests
`sim/tests/test_core_v3_rerun.py` (the 1961 rerun on both paths; no test file of its own); `test_core_v3_year.py` (resume rereads the
steer and applies new items only).

## Known faults, held items and policy decisions
- Portability: `STEER_DIR` is a hard-coded path to the main checkout.
- Engine fault: `BUDGETS` is hard-coded for 1961 (RERUN-1961 open question 3). From 1962 a halt's budget answers must be written as
  `set_param` directives on v3 levers (`plan.*`, `tax.*`, `budget.*`), because budget pins have no v3 reader.
- Held: catalogue `force` measures and foreign `credits` entries have no v3 reader. A halt answer that needs one is a builds-file item,
  or a `set_param` on `aid.*` or `row.*`.
