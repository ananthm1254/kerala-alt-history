status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-25 by Claude
phase: B, wave 3 (D8 B-1; `sim/design/D11-build-phase-B.md`)
depends: T-0050 and T-0051 merged; research R-B-AG (crop areas and output 1950–56). If R-B-AG is not merged, start on
the weak placeholders in item 2 and list them.

# T-0053: Agriculture v2: crops by taluk and stage, the food balance, flood and drought handlers

## Read this first
- The working rules of T-0035 apply: follow the spec literally, work only in the worktree, use the interpreter, write
  `BLOCKED:` when stuck. Commit after each numbered item.
- Read `sim/design/D11-build-phase-B.md` §2, rules R1–R8. Read R2 closely: agriculture is a **rebuilt** engine. Its
  legacy path stays to 1951-12, a twin `agriculture_v2` runs in shadow and conditioned in 1949–51, and the v2 path is
  native from 1952-01.
- **Canon parity P′ must hold.** `agriculture.food`, `agriculture.harvests`, `agriculture.stock_t` and the three rice
  indicators are canon-facing to 1951-12, and must not change there.
- Report 1952 against the reference (D11 R3).
- Last commit message: `T-0053: agriculture v2`.

## Scope
- `sim/kerala_sim/world/kits/crops.py` (new)
- `sim/kerala_sim/world/engines/agriculture.py`
- `sim/kerala_sim/world/engines/agriculture_v2.py` (new, the twin)
- `sim/kerala_sim/world/engines/climate_m.py` (a new `by_div` field only)
- `sim/kerala_sim/monthly/economy_m.py` (`climate_month` gains `by_div`; nothing else)
- `sim/kerala_sim/econ/monthly.py` (the `output_from` input form only)
- `sim/params/agriculture_v2.yaml` (new)
- `sim/params/conditioning.yaml` (the agriculture block)
- `sim/params/econ_monthly.yaml` (the A02 input row)
- `sim/params/demography_v2.yaml` (the A06 row in `mort_inputs`, if T-0054 has merged; otherwise a `NEEDS:` line in the report)
- `sim/params/impacts/agriculture.yaml` (new)
- `sim/params/engine_versions.yaml`, `sim/params/world_modes.yaml`, `sim/params/engines.yaml` (agriculture rows)
- `sim/params/schema.yaml` (the new fields)
- `sim/data/manual/crop_area_output_1951.csv` (new, from R-B-AG or the placeholders)
- `sim/ENGINES.md` (A-AG2v2 and every new id)
- `sim/tests/test_crops_kit.py` (new)
- `sim/tests/test_agriculture_v2.py` (new)
- `sim/tests/test_channels.py` (rows C01, A02, A06, X04)
- `sim/design/interaction_matrix.csv` (`today` of those rows only)
- `sim/runs/_ref/phaseB-1952/` (refresh)
- the task status line and `collab/reports/T-0053.md`

## Items
1. **Rain by division** (C01 input).
   - `climate_month` adds `by_div`:
     - Travancore, Cochin and Malabar take the IMD `KERALA` subdivision;
     - Canara takes `COASTAL KARNATAKA` (both in `data/raw/imd_subdivision_rainfall_1901-2015.csv`).
     - Each division gets rain mm, its 1901–46 normal and the ratio.
   - The statewide fields and the flood and drought flags are unchanged. This is canon-facing: test that 1947–51 is
     identical.
2. **Crop table** (`data/manual/crop_area_output_1951.csv`, `params/agriculture_v2.yaml`).
   - Crops:
     - rice by season (virippu, mundakan, puncha);
     - tapioca, coconut, pepper, arecanut, banana and plantain, cashew (smallholder), pulses.
     - Rubber, tea and coffee estates belong to the plantations engine (T-0060). Leave them out, and note them.
   - Per crop: area by division 1951 (ha), output (t), and the calendar of stages by month (sowing, vegetative,
     flowering, harvest), each with its source tag.
   - **Taluk split:** division area × the taluk's share of the division's rural population (demography's geography,
     `Geo`). This is **A-AG-v2-1** (weak). Replace it by real taluk areas if R-B-AG finds them.
   - **Placeholders if R-B-AG is missing:**
     - rice keeps A-AG1 and A-AG2;
     - the other crops get areas `NEEDS-DATA`, set to 0 so they add nothing.
     - The kit and the tests still work.
3. **The kit** (`kits/crops.py`), pure functions with no World.
   - `stage_response(crop, stage, rain_ratio) -> float`: the yield factor from one month's rain in one stage.
     - For rice, the A-AG3 shape spread over its stages, so that the season's product reproduces `crop_index` within
       1e-6 on 1901–1946 rain. Test this.
     - For the other crops, one curve per crop: dry-side elasticity, wet gain and flood loss, with sources or `weak`.
   - `season_output(crop, taluk, season, rain_by_month, yield_mult=1.0) -> t`.
   - `food_balance(month, stocks, arrivals, need_by_age, imports_rule) -> dict`.
     - It keeps A-AG6's import rule and A-AG7's premium.
     - It adds tapioca as a substitute: **A-AG-v2-2** (weak). In a short month, tapioca covers part of the rice gap up
       to its stock.
     - It applies the rice-stock clamp (a stock never below 0) and A-FB4's 5% handling loss. Both are F12 items, and
       move numbers only from 1952.
   - `need_by_age`: rice need from `demography.N` by age (adult-equivalent weights, **A-AG-v2-3**), not one figure per
     head.
4. **The twin and conditioning** (D7 §3, offset "a yield multiplier per season so rice output equals canon").
   - `agriculture_v2` runs in shadow in 1949–51 with `condition: true`.
   - For each rice season it solves `yield_mult` so its rice output equals the canon harvest in the legacy
     `agriculture.harvests`. Log each value as `A-CC-agriculture-<year>`.
   - Bounds go in `params/conditioning.yaml` (default ±25%). An offset outside them is written as a clash record,
     never clipped.
   - The canon's flood and drought months come through the climate flags (canon climate records are imported).
   - At 1952-01, the main engine takes the twin's stocks and its crop states in the field through the T-0050
     handover. The offsets end.
5. **The v2 path from 1952-01.**
   - `agriculture` writes its usual channels from the kit. `food`, `stock_t` and `harvests` keep their keys, so
     money, hazards and politics read them as before.
   - It adds:
     - `agriculture.output[t; crop]` (taluk × crop, t per month at harvest);
     - `agriculture.value[crop]` (Rs lakh, at the drivers' or the legacy crop prices);
     - `agriculture.labour_demand[t; m]` (person-days by taluk, from stage × area × days per ha, **A-AG-v2-4**; for
       T-0057);
     - `agriculture.food_stress` (0–1).
   - **A02:** in `econ_monthly.yaml`, an `output_from` input for the crop sectors (rice_food, coconut_coir's
     coconut part, cashew), so econ_m's crop-sector output equals `agriculture.value`.
     - Add the `output_from` form to `econ/monthly.py`: the sector's month output is the channel value, and the rest
       of the month step is unchanged.
     - I-5's output check (T-0052) then holds by construction. Test it.
6. **Handlers** (`params/impacts/agriculture.yaml`).
   - Bus `flood`, from T-0055 later: stage loss share by crop and stage (X04, **A-AG-v2-5**) in the event's taluks.
   - Bus `drought`: an extra loss beyond the rain response, only when the event carries `irrigation_failure: true`.
   - Until T-0055 emits these, test them with toy events.
   - The climate flood flag keeps acting through `stage_response`. Do not count a flood twice: a bus flood in a
     month whose climate flag is set adds only the event's extra damage. Write the rule in the yaml.
7. **A06, food stress to mortality.** `agriculture.food_stress` goes to demography's mortality multipliers through
   `demography_v2.yaml` `mort_inputs`. That intake is built in T-0054.
   - The threshold rule is A-EC49, moved from the annual econ rule.
   - If T-0054 has not merged, write the row's spec in the report as `NEEDS: T-0054` and skip only this item.
8. **Tests.**
   - The kit's rice equivalence on 1901–46.
   - Conditioned 1949–51 rice equals canon within 1e-9, with offsets logged.
   - P′ passes.
   - A native 1952 year runs, with the food balance closed every month (the physical account I-4) and no negative
     stock.
   - The channel tests for C01, A02, A06 (if item 7 is done) and X04. Set `today` in the matrix for each that passes.
9. **Refresh the 1952 reference** and report the diff, explaining every canon-facing indicator that moves by more
   than 1%. Rice stock months, imports and premium will move because of F12 and tapioca.

## Done when
- Every item is done, or skipped with its reason.
- The new tests pass, and so do the full suite and P′.
- A native 1952 year runs in at most 60 s.
- The report has:
  - the crop table with its sources and placeholders;
  - the 1949–51 offsets and clashes;
  - the 1952 diff;
  - every assumption added.

## Context
- `sim/kerala_sim/monthly/economy_m.py` (A-AG1–A-AG7), `sim/design/D7-canon-conditioning.md` §3, `sim/design/D3-coupling.md` §4.3
- `collab/reviews/validator-T-0041-T-0045.md` F12, the R-B-AG research file when it exists

## Review
Reviewed and merged 2026-10-27 (main, batch 1-2 stack). 704 pass on the merged tree (parallel suite), P' and parity pass. A later T-0056 commit restores the rice import post that the v2 path had dropped. The July 1952 rice-stock dip is explained in the report.
