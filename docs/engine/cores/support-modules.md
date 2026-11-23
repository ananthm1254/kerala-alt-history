# Support modules (no monthly core of their own)

| Module | What it is | Page or entry point |
|---|---|---|
| `tick.py` | the `Sim` class, the monthly order of cores, the month's identity checks and `record`; `build()` | `docs/engine/overview.md` section 2 |
| `state.py` | the `V3State` dataclasses (population, cells, sectors, ledger positions, stores) and the dimension names | overview section 1 |
| `levers.py` | `Levers`: load `core_v3.yaml`, `at(name, label)`, `set(name, value, from)`, `snapshot` | overview section 4, `docs/year-cycle/levers.md` |
| `cuts.py`, `export.py` | the cutover | `cutover.md` |
| `common.py` | shared primitives of the round-12 cores: `LagBuffer` (a ring of monthly values with a lagged window mean, for gestation lags); `nerlove(x, target, lam_year)` (one month of partial adjustment at an annual speed: `x + (1 - (1 - lam)^(1/12)) (target - x)`, see code); `BoundedStock` (`S <- clip(S + in - out, lo, hi)`, returning what actually moved, so stocks are conserved) | used by `world_prices_core`, `fisheries_core` |
| `kits.py` | numeric kits: rain arrays from the IMD subdivision table, rice crop indices and harvest weights by month, the rice seasonal profile, `ema`, a lognormal CDF, the goods-to-sectors spending matrix | used by `crop_core`, `production`, `households` |
| `compare.py` | stage-4 tool: yearly comparison of a v3 run with the legacy baseline, and timing (`python -m kerala_sim.core_v3.compare`) | writes `core_v3_out/compare.json` |
| `legacy_run.py` | stage-4 tool: one autonomous World run 1962-66 from the approved 1961 World, the legacy baseline | writes `core_v3_out/v3trial-legacy.json` |
| `rerun_1961.py` | the 1961 rerun on v3 (V3-76): cut 1960-12, the approved 1961 steer, variants and an ensemble for the election | `collab/core-v3/RERUN-1961.md`; writes `core_v3_out/rerun_1961.json` |
| `urban_ext.py`, `urban_data.py` | parts of the urban core | `urban_core.md` |
| `steer_v3.py` | the steer adapter | `steer_v3.md` |
| `year.py` | the year-cycle adapter | `year.md` |
