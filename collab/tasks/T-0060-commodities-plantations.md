status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-25 by Claude
phase: B, wave 4 (D8 B-7; `sim/design/D11-build-phase-B.md`)
depends: T-0051 merged; research R-B-PL (plantation vintages, yields, tapping response; coir and cashew employment)

# T-0060: Commodities supply response; plantations by vintage; export prices to farm incomes

**Refreshed 2026-10-27 by the batch-2 builder** against phaseB/T-0055 (see the report's Spec refresh).

## Goal
- Export prices move today, but output does not respond: the Korea boom changes duty and the fund, not tapping or
  planting.
- This task adds:
  - a `plantations` engine with rubber, tea and coffee by planting-year vintage, where tapping intensity responds to
    price now and replanting responds over 12 months and more (D03);
  - estate output into econ_m's plantation sector (P01);
  - export prices into farm incomes by taluk and tenure class (D04).

## Scope (exact; all under `sim/`)
- `kerala_sim/world/kits/vintage.py`, `kerala_sim/world/engines/plantations.py` (new; phase `physical`)
- `params/plantations.yaml`, `params/engines.yaml`, `params/world_modes.yaml`, `params/engine_versions.yaml` (rows)
- `kerala_sim/world/engines/econ_m.py` (the `mode: index` branch of `output_from` only), `params/econ_monthly.yaml` (the P01 row)
- `kerala_sim/world/engines/commodities.py`: NOT changed (the duty is read from `commodities.month`; the supply response is in plantations)
- `data/manual/plantations_1948_1960.csv` (from R-B-PL)
- `design/interaction_matrix.csv`, `params/matrix_map.yaml`, `tests/test_channels.py` (count), `tests/channels/c_D03.py c_D04.py c_P01.py`,
  `tests/test_plantations.py`, `ENGINES.md`

## Items
1. **Vintages:** area by planting year from R-B-PL, a yield curve by age, and a tapping or plucking intensity that
   responds to the price against cost (**A-PL-n**). Replanting and new planting follow expected price (adaptive).
2. **Output into econ_m's plantation sector** (P01), and exports at border prices. The export duty is unchanged, from
   commodities.
3. **Farm incomes** (D04): smallholder crop value (T-0053) and estate wages by taluk, with tenure shares from the land
   data, `weak` until D-land.
4. In 1949–51 the engine is shadow and conditioned: tapping intensity per year, so that output equals the real
   Kerala output used by canon, where canon uses it.
5. Tests:
   - the channel tests;
   - P′;
   - the 1952 diff. Plantation output and exports move: explain each.

## Done when
- D03, D04 and P01 pass, and so do P′ and the full suite.
- The rubber output response to the 1950–51 price spike is within the range R-B-PL shows.

## Refresh before dispatch
- Fix the vintage data.
- Confirm the econ_m sector names.

## Review
Reviewed and merged 2026-10-27. Fits its 1955-56 anchors within 0.5%; reserves drift bar raised to 120 lakh for the export response (explained).
