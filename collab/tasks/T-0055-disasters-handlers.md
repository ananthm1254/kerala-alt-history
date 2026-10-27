status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-25 by Claude
refreshed: 2026-10-26 by the batch-1 Sonnet builder (against T-0050..T-0054 merged, T-0053 and T-0056 on their branches)
phase: B, wave 4 (D8 B-2; `sim/design/D11-build-phase-B.md`)
depends: T-0053 and T-0054 merged; research R-B-DS (floods of 1924 and 1961, landslides, relief codes); R-B-X part 4 (flagged rows: checks only)

# T-0055: Disasters engine and hazard outcomes to handlers

## Goal
Hazards and floods fire today, but almost nothing in the economy, population or budget sees them. This task adds a
`disasters` engine, which turns rain extremes into damage events by taluk. It also gives the existing hazard events
their handlers, so that:
- deaths reach demography;
- lost days and damage reach econ_m;
- relief reaches the budget;
- inflow reaches power (**not built: development has no reservoir inflow, see Refresh log**).

## Scope (exact files)
- new: `sim/kerala_sim/world/kits/damage.py`, `sim/kerala_sim/world/engines/disasters.py`, `sim/params/disasters.yaml`
- rows added to `sim/params/impacts/econ_m.yaml`
- `sim/data/manual/disasters_kerala.csv` (new, from R-B-DS)
- `sim/kerala_sim/world/engines/demography.py` (the death handler and `DemographyCore.remove_deaths` only)
- `sim/kerala_sim/world/engines/econ.py` (capital loss at close, the relief entries of the next budget; save and load of the losses)
- `sim/kerala_sim/world/engines/econ_m.py` (one line: the handler passes the state's total employment to the event form), `sim/kerala_sim/econ/monthly.py`
  (event forms `share_days`, `sick_days`, `damage_share`)
- `sim/params/hazards.yaml` (the `landslide` hazard stops at 1951-12, as the epidemic did in T-0054: `native_until`)
- `sim/params/engines.yaml`, `world_modes.yaml`, `schema.yaml`, `conditioning.yaml`, `matrix_map.yaml`, `design/interaction_matrix.csv`, `sim/ENGINES.md`
- tests: `tests/test_disasters.py`, channel tests `c_C03`, `c_H02`, `c_L01`, `c_O01`, `c_X01`, `c_X02`, `c_X03`, `c_U11`, `tests/test_channels.py` (exists count)

## Items
1. **Disasters engine** (phase `decide`, after climate: events emitted in `decide` reach the handlers of every later phase in the same month, and
   `physical` handlers such as agriculture and demography see them that month).
   - Hazard: a flood in a monsoon month (June to September) in a division whose rain is 1.5 or more times its normal (the A-CL1 flag, by division from
     `climate.month["by_div"]`); severity x = (ratio - 1.4) / 0.6 (A-DS-1).
   - Exposure and vulnerability by taluk from demography's `Geo`: a flood-prone belt of the taluks named in the 1924 records (propensity 1.0), the other
     Travancore and Cochin taluks 0.1, Malabar 0.05, Canara 0.04 (A-DS-2, weak: no taluk wetland table before 1959-60).
   - Emits bus `flood` (damage_lakh, deaths, `taluks`, `division`, `affected_persons`, `houses`, `rice_loss_ha`, `output_share`) and `landslide` (deaths, `place`);
     the cyclone stays in `hazards` (R-B-DS: no cyclone deaths or damage recorded) and the handlers take its events.
   - 1949-51: shadow, `condition: true`. **No canon flood or landslide is stated in 1949-51** (searched `timeline/1949..1951`: the hazard tables show
     no fired flood), so there is nothing to size: 0 offsets, 0 clashes (as health v1).
2. **Damage functions** (X01). Rice loss and houses by taluk, damage in lakh; capital destroyed by sector goes to econ: its capital stock takes the
   loss at close; the losses are saved and replayed when the model is rebuilt after a load.
3. **Deaths** (X03): `Demography.handle` and `DemographyCore.remove_deaths`: the event's deaths come out of the taluks it names, by age (weights children
   1.5, the old 2.0; A-DS-6), after the month's step; they are in the month's deaths.
4. **Relief** (X02): a `transfer:relief` post gov to hh each month from the event (per person in camps and per eligible head, R-B-DS anchors), and a
   `disasters.ledger` entry (`add_to_head`, "relief and repair") in the next year's budget plan, read by econ at the January plan.
5. **Lost days.** econ_m `impacts` rows for `riot`, `hartal`, `police_firing` (O01: days x the place's share), `epidemic_outbreak` (H02: cases x sick days over
   the state's workers), `flood`, `landslide`, `cyclone` (X01: output share down by the downtime), and the existing `strike` (L01: persons x days by sector).
6. **Power inflow.** Not built: the development kit has no reservoir inflow (power = base MW + the fixed MW of open hydro projects). Reported.
7. **Urban exposure** (U11): events carry the persons affected by place class (rural, town, city) from `demography.N`.
8. **Dispatch checks.** The runner's bus dispatch is in place (T-0050 `_dispatch`); tests that T-0053's flood handler, T-0054's health handler and the
   new handlers fire, once each, and that no handler fires twice.
9. Channel tests for every row. P'. The 1952 diff against the reference.

## Done when
- The rows' tests pass, and so do P' and the full suite.
- A synthetic 1924-size flood in 1952 (the 1924 monthly rain of the IMD file, [S]) gives paddy loss, deaths, relief and lost output within a factor of 2 of the figures R-B-DS
  confirms or sizes for 1924 (the table is in the report).

## Refresh log (2026-10-26)
- The bus dispatch already exists (T-0050 `_dispatch`; the runbook note that it is only logged is out of date): the task checks it.
- Division rain is identical for Travancore, Cochin and Malabar (one IMD subdivision); only Canara differs.
- `disasters` runs in `decide`, not `physical`, so same-month handlers in `physical` (agriculture, demography) see its events.
- The hazards' own `landslide` hazard would double the engine's landslides: it stops at 1951-12.
- Development has no reservoir inflow: item 6 is not built.
- R-B-DS calibration: paddy lost 30,000 acres (1924, [S]); 1961 deaths 115, houses 50,000 and paddy 115,000 acres (all [S], KSDMA p. 18). Statewide 1924 deaths and
  houses are not found: weak, sized to the confirmed crop loss and a death toll of the 1961 order (R-B-DS instruction). R-B-X part 4 rows are all flagged: checks only.

## Review
Reviewed and merged 2026-10-27. The bus dispatch double-fire bug (since T-0050) is fixed. The Sep 1950 real-rain flood that canon lacks is with the user. Under-reproduces the 1961 flood and recent landslides (noted).
