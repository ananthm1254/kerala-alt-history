status: draft
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-25 by Claude
phase: B, wave 5 (D8 B-8; `sim/design/D11-build-phase-B.md`)
depends: T-0051 and T-0055 merged; research R-B-FC (unit costs 1950–56, budget heads by department)

# T-0058: Fiscal capacity by head; the power shortfall into econ_m

**Draft.** Claude refreshes it against the merged T-0051 and T-0055 before dispatch.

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

## Scope (to be confirmed)
- `world/kits/capacity.py`, `world/engines/capacity.py` (new; phase `public`, after econ)
- `params/capacity.yaml`
- `params/econ_monthly.yaml` (the `power` channel input)
- `world/engines/development.py` (`power.shortfall` channel only)
- `data/manual/unit_costs_1950_1956.csv` (from R-B-FC)
- tests and matrix rows F01, W02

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
<!-- Claude fills this in -->
