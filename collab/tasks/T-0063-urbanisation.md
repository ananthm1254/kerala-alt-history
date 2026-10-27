status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-25 by Claude
phase: B, wave 7 (D8 B-9, D9 §4.2; `sim/design/D11-build-phase-B.md`)
depends: T-0059 and T-0061 merged

# T-0063: Urbanisation: moves between places, reclassification, urban shares to politics, urban and rural CPI

**Refreshed 2026-10-27 by the batch-2 builder** against phaseB/T-0062: built in part (U01, U02); the reclassification, U08 and U09 are deferred (see the report).

## Goal
D9 §4.2:
- people move between rural places, towns and cities by expected income (Harris–Todaro), amenities, the network of
  earlier movers, and travel time (T-0061);
- places are reclassified from rural to town when they cross the census definition's thresholds;
- politics reads the urban shares of seats from the population array, retiring A-PO-E8's fixed path;
- urban and rural CPI baskets differ.

## Scope (exact; all under `sim/`)
- `kerala_sim/world/kits/migration.py`, `kerala_sim/world/engines/migration.py` (new; phase `physical`, after demography), `params/migration.yaml`
- `params/engines.yaml`, `params/world_modes.yaml`, `params/schema.yaml`, `design/interaction_matrix.csv` (U01, U02), `params/matrix_map.yaml`, `tests/test_channels.py` (count), `tests/channels/c_U01.py c_U02.py`, `tests/test_migration.py`, `ENGINES.md`
- `demography.py` is not changed: the engine moves people in `DemographyCore.N` in place. Not built: `politics.py` (U08), the CPI split in `econ/monthly.py` (U09)

## Items
1. **Moves:**
   - a monthly logit by origin and destination place over the expected-income gap (wage × job chance), amenities
     (T-0058 capacities), network stock and travel time (**A-MG-n**);
   - calibrated so that the real-mode urban share runs 15.1, 16.3, 18.7% in 1961, 1971 and 1981 (D9; `urban_series.csv`).
   - The calibration is reported as a fit, with its parameters.
2. **Reclassification:** the census-town rule (population, density, non-farm share) is applied yearly and is
   switchable.
3. **U08:** politics' seat urban shares come from `demography.N[u]`. A-PO-E8 is retired from 1952 and kept for
   1947–51.
4. **U09:** urban and rural CPI from NSS basket weights (T-0056's basket split by settlement class).
5. Tests:
   - the real-mode 1961–81 urban-share bar, within ±1.5 points;
   - the channel tests;
   - P′;
   - the 1952 diff.

## Done when
- The rows pass, and so do P′ and the full suite.
- The real-mode urban-share bar holds.

## Refresh before dispatch
- Confirm the settlement-class arrays in demography (T-0043 has towns).
- Confirm the travel-time interface (T-0061).

## Review
Reviewed and merged 2026-10-27, partial: U01 and U02. Reclassification, U08 and U09 deferred. The 1975-06 rice I-4 halt goes to T-0065.
