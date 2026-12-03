# kerala_econ

Rust economic engine, Phases 1 to 6 (`docs/new_engine/phase1_2.md`, `phase3_4.md`, `phase_4_5_5_6.md`, `phase6_gemini_inputs.md`; latest report `phase6_REPORT.md`). Changes from those specs: `DEVIATIONS.md`.
`config/kerala_full/` is the researched catalogue (`tools/gen_kerala_full.py`, `tools/validate_catalog.py`); the engine loads it through `econ-config/src/catalog.rs` and calibrates its capacities at boot (`FULL_CATALOG_DIAGNOSTIC.md`).
It is **not calibrated** and is not the engine of record. The legacy Python core v3 is.

## Engine switch
Lever `econ_rs.mode` in `sim/policy/params/core_v3.yaml` (V3-285 to V3-287), dated like any lever. The deprecated
`econ_rs.on` 1 acts as mode 1.

| Value | What runs |
|---|---|
| 0 (default) | Legacy core v3 alone. `kerala_econ` is never imported, so no Rust toolchain or wheel is needed. |
| 1 (shadow) | Legacy core v3, of record, plus one tick of `kerala_econ` a month on `config/kerala_full` at the real 1961-12 cutover, on v3's inputs. Headlines and a v3-against-Rust parity block go in the month record under `econ_rs`. Nothing flows back. `tools/econ_rs_parity_report.py` writes `PARITY_SHADOW.md`. |
| 2 (live_econ) | Milestone 9B: the single economic owner. v3's economic cores do not run (`tick.ECON_STEPS`); Rust ticks once in their place on v3's levers (`sim/kerala_sim/core_v3/econ_rs_bridge.py` `LEVER_MAP`, including Acts and steer `set_param`) and the non-economic cores' feeds (persons and January mobility, skill groups, health, payroll cadres, diffusion, salinity, sand, fish, tree crops, hazards, abkari excise, Acts' spending), and its month is written into V3State for politics, elections, the legislature, government and the reporters. v3's ledger is frozen; the checks are the Rust invariants (`RS-ledger`, `RS-HH-3`, `RS-rounding`, `RS-class`). The calibrated opening is cached on disk (`sim/core_v3_out/econ_rs_cal/`). Report: `docs/new_engine/phase9B_REPORT.md`. |

Steer it with a `set_param` directive, or `levers.set("econ_rs.mode", 1, "1962-01")`. Rust directives (an Act's
`SpawnCompany`, `UnlockPath`, ...) can be queued in `sim.econ_rs_directives`.

Limits:
- The record stays in the Sim's `history` (the pickle). `year.py` does not write it to `months.json` or `indicators.csv`.
- A Sim pickled before V3-285 or V3-287 has no such lever in its table. It runs legacy as normal, but `levers.set` cannot switch it on.
- A Sim whose shadow ran on an older module holds an old snapshot, which the new module refuses.

## Build and test (Windows, from this folder)
Needs Rust (stable, MSVC, `cargo` on PATH) and VS 2022 Build Tools (C++).

```powershell
cargo test
```

```powershell
C:\Users\anant\kerala-econ-venv\Scripts\maturin.exe build --release -m crates\econ-py\Cargo.toml -i C:\Users\anant\kerala-econ-venv\Scripts\python.exe
```

`maturin develop --release -m crates\econ-py\Cargo.toml`, with `VIRTUAL_ENV` set to `C:\Users\anant\kerala-econ-venv`,
installs it into that venv instead. The sim's tests (`C:\Users\anant\kerala-alt-history\.venv`) find the wheel unzipped in
`target\pymodule` on their own.

Install the wheel from `target\wheels\` into the Python that will import it (`pip install <wheel>`), or unzip it to
`target\pymodule` and add that folder to `PYTHONPATH`. It is an abi3 wheel (Python 3.10 or later). Then:

```powershell
C:\Users\anant\kerala-econ-venv\Scripts\python.exe -m pytest tests\py -q
```

The switch test is `sim/tests/test_core_v3_econ_rs.py`; its two on-path tests are skipped without the module.

## Cutover
`tools/export_econ_rs_cutover.py` (run with the sim's Python from `sim/`) writes `config/kerala_full/cutover_1961.toml`:
Core v3's 1961-12 state at its own levels (450 cells, the opening ledger totals, outside flows and the calibrator's
targets). `overlay.toml` names it (`[engine] cutover`) and the loader merges it after the overlay. The boot calibrator
solves the opening in two passes (`econ-engine/src/calibrate.rs`; `DEVIATIONS.md` D-100). `--target starter` writes the
old v1 overlay for the starter fixtures (`config/cutover_1961.toml`, fixture levels).

## Ensembles and directives
`kerala_econ.run_ensemble(config_dir, overlay_toml, monthly_inputs, seeds)` runs one booted engine under every seed in
parallel (rayon, GIL released) and returns p10/p50/p90 by month. Seeds differ through the world price shocks, so pass
`"[engine]\nshocks_on = true"` as the overlay. `MonthlyInput.directives` takes `SpawnCompany`, `AddFacilityProject`,
`Nationalise`, `UnlockRecipe`, `UnlockPath` and `UnlockGood` (dicts with a `kind`; in Python build them with
`kerala_sim.core_v3.econ_rs_core.directive` or `queue_directive`, which check the fields).

## Milestone 8 (`DEVIATIONS.md` D-122 to D-131)
- **Taluks.** `SpatialState.recipe_base_share` / `recipe_taluk_share` replace the static locations: a facility placed in a
  taluk (`AddFacilityProject.taluk_id`, a spawned facility's `taluk`) stands there, and the recipe's share is
  capacity-weighted. `[spatial] service_clustering_on` (kerala_full) moves `cluster_goods` toward taluk purchasing power
  (`MonthlyOutput.taluk_income_share`, `taluk_service_share`). Recipe `hq_corporate_office` (kerala_full, era 1970s) is a
  head office to place in a city.
- **Goods.** `UnlockGood { good_id, target_availability, ramp_months }` and lever `good.avail.<good>`; `[households]
  sol_adoption_on` gates each cell's availability by a need item's `min_sol` / `sol_steepness`
  (`MonthlyOutput.good_adoption_mean`); `unlock_ramp_months` ramps unlocked recipes' goods.
- **Policy levers** (all 0 / off by default): `fx.min_rate`, `credit.dfi_lakh_pa` (`dfi_credit_disbursed`),
  `soe.auto_infra_on` with `_util_thresh`, `_fill_thresh`, `_cap_gdp` and `[firms] auto_infra_recipes`
  (`auto_infra_starts`, `auto_infra_capex`); `[finance] car_retain_thresh` (kerala_full 0.15). The three levers are held
  at 0 while the cutover is calibrated. Snapshot tag `KE13`.
- `tools/run_mode2_trial_1962.py` writes `MODE2_TRIAL_1962.md` (1962 under mode 0 and mode 2).

## Layout
`econ-ledger` (7x9 accounts) <- `econ-types` <- `econ-config` (TOML compiler, levers) <- `econ-prod`, `econ-households`,
`econ-world` (trade, FX), `econ-firms` (companies, investment, FDI), `econ-finance` (banks, debt, portfolio),
`econ-labour` (divisions, matching, mobility, wages, TFP; lever `labour.on`), `econ-construction` (projects, housing; lever
`construction.on`), `econ-spatial` (taluk graph, local clearing, commuting; `engine.spatial_mode = "taluk"`) <-
`econ-engine` (the monthly tick; acceptance tests in its `tests/`) <- `econ-py` (Python module).

`config/cells.toml` and the figures in `world.toml`, `companies.toml` and `banks.toml` are **placeholders**.
