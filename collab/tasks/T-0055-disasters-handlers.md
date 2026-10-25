status: draft
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-25 by Claude
phase: B, wave 4 (D8 B-2; `sim/design/D11-build-phase-B.md`)
depends: T-0053 and T-0054 merged; research R-B-DS (floods of 1924 and 1961, landslides, relief codes)

# T-0055: Disasters engine and hazard outcomes to handlers

**Draft.** Claude refreshes the Scope and interfaces against the merged T-0053 and T-0054 before dispatch.

## Goal
Hazards and floods fire today, but almost nothing in the economy, population or budget sees them. This task adds a
`disasters` engine, which turns rain extremes into damage events by taluk. It also gives the existing hazard events
their handlers, so that:
- deaths reach demography;
- lost days and damage reach econ_m;
- relief reaches the budget;
- inflow reaches power.

## Scope (to be confirmed)
- `world/kits/damage.py` and `world/engines/disasters.py` (new)
- `params/disasters.yaml`, `params/impacts/{demography,econ_m,development,econ}.yaml`
- `data/manual/disasters_kerala.csv` (new, from R-B-DS)
- `world/engines/demography.py` (the death handler only)
- `world/engines/development.py` (the inflow handler only)
- `world/engines/econ.py` (capital loss and relief at close only)
- tests and matrix rows C03, H02, L01, O01, X01, X02, X03, U11

## Items
1. **Disasters engine** (phase `physical`, after climate).
   - Hazard × exposure × vulnerability by taluk, from `climate.month["by_div"]` and the taluk exposure table (low-lying
     share, slope share).
   - It emits bus `flood`, `landslide` and `cyclone` events with damage_lakh and deaths.
   - In 1949–51 it is shadow and conditioned: canon floods (climate flags and canon events) are sized to the canon's
     stated deaths and damage, where canon states them.
2. **Damage functions** (X01). Capital destroyed by taluk and sector. econ's capital stock takes the loss at close.
   Houses go to household wealth later (G-19).
3. **Deaths** (X03): a death handler in demography, deaths by age and place from the event.
4. **Relief** (X02): a relief post gov → hh, per affected person and per house, from the relief codes (R-B-DS).
   econ's budget sees it as an extra spending head in the year.
5. **Lost days.** econ_m `impacts` rows for:
   - `riot`, `hartal` and `police_firing` (O01: days × the taluk's share);
   - `epidemic_outbreak` (H02: cases × sick days);
   - the full L01 for strikes (persons × days by sector, extending T-0051 item 5).
6. **Power inflow.** A flood raises the reservoir inflow in the development kit's hydro model, where the model has
   one.
7. **Urban exposure** (U11): flood and landslide exposure by place, using the settlement shares of demography.
8. Channel tests for every row. P′. The 1952 diff against the reference.

## Done when
- The rows' tests pass, and so do P′ and the full suite.
- A synthetic 1924-size flood in 1952 gives deaths, damage, relief and lost output of the size R-B-DS shows for 1924,
  within a factor of 2. The comparison is reported.

## Refresh before dispatch
- Use the handler and registry formats exactly as merged in T-0051, T-0053 and T-0054.
- Add R-B-DS's sources.
- Decide the taluk exposure source.

## Review
<!-- Claude fills this in -->
