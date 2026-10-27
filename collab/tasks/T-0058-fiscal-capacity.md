status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-25 by Claude
phase: B, wave 5 (D8 B-8; `sim/design/D11-build-phase-B.md`)
depends: T-0051 and T-0055 merged; research R-B-FC (unit costs 1950–56, budget heads by department)

# T-0058: Fiscal capacity by head; the power shortfall into econ_m

**Refreshed 2026-10-27 by the batch-2 builder** against phaseB/T-0057 (see the report's Spec refresh).

## Goal
- Only Development Fund projects add capacity today. Ordinary spending on schools, hospitals and roads builds nothing.
- This task turns the budget's spending heads into capacity stocks (F01):
  - teachers and schools;
  - beds and dispensaries;
  - road miles.
  Each has a cost per unit, a build lag and depreciation.
- It also wires the power shortfall into econ_m's utilisation (W02).
- The capacities feed health (the T-0054 capacity term), education (`pop.edu` flows later in D-edu), and travel time
  (T-0061).

## Scope (exact; all under `sim/`)
- `kerala_sim/world/kits/capacity.py`, `kerala_sim/world/engines/capacity.py` (new; phase `public`), `params/capacity.yaml`
- `kerala_sim/world/engines/development.py` (`development.power` only), `kerala_sim/world/engines/health.py` (the beds reader), `kerala_sim/econ/monthly.py` (the `power_shortfall` form), `params/econ_monthly.yaml` (four `power` input rows)
- `params/engines.yaml`, `params/world_modes.yaml`, `params/schema.yaml`, `design/interaction_matrix.csv`, `params/matrix_map.yaml`, `tests/test_channels.py` (count), `tests/channels/c_F01.py c_W02.py`, `tests/test_capacity.py`, `ENGINES.md`
- `data/manual/unit_costs_1950_1956.csv`: not created (R-B-FC has no usable unit cost for these stocks; the figures it has are in `params/capacity.yaml` comments)

## Items
1. **Capacity per head.** Spending by head from econ's budget, divided by the unit cost, gives additions after a build
   lag (**A-FC-n**), less depreciation. The 1951 opening stocks come from canon and the 1951 census (schools, beds),
   with sources.
2. **Development projects** keep adding their capacity. Avoid counting twice: a head's spending that is a Fund project
   is not counted again.
3. **Power:**
   - the development kit's supply against demand gives `development.power.shortfall[sector]`;
   - econ_m's `power` multiplier is 1 − shortfall × the sector's power intensity (**A-EM-W02**; anchors: the KSEB cuts
     of 1983 and 1987 in `econ_kerala_power_kseb.csv`).
   - A `load_shedding` bus event when the shortfall exceeds a threshold.
4. **Readers:**
   - health reads beds and dispensaries;
   - D-edu later reads teachers;
   - T-0061 reads roads.
5. Tests:
   - the channel tests for F01 and W02;
   - P′;
   - the 1952 diff.

## Done when
- F01 and W02 pass, and so do P′ and the full suite.
- The capacity stocks per head in 1952 are reported, with sources, against the 1951 census levels.

## Refresh before dispatch
- Confirm the budget-head names in econ's fiscal state.
- Confirm the power fields in the development kit.

## Review
Reviewed and merged 2026-10-27. The power shortfall (25% by 1958) follows from Sengulam stalling on money in the status-quo run; it is a 1952+ steering matter, raised with the user.
