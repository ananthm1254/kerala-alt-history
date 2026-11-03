status: review
runner: cli
model: claude-sonnet-5-5
created: 2026-11-03 by Claude (side session of the 1954 cycle), branch `hh/T-0083`

# T-0083 / T-0084: household cells v2 (D13), shadow 1952-53, native from 1954-01

## Goal
Build the approved D13 engine so the 1954 year cycle runs on it: 450 cells (division x settlement x community x class), income from the flows econ_m already
posts, a Linear Expenditure System with a subsistence floor, the deprived share and unmet need, a deposits memo, invariants HH-1..3 monthly, January class
transitions, the politics input `deprivation` (replacing `bust_distress` from 1954-01, `boom_gap` kept) and the class shares (D-HH-4).

## Scope
- `sim/kerala_sim/world/engines/households.py`
- `sim/kerala_sim/world/kits/les.py`
- `sim/params/households.yaml`
- `sim/params/households_baseline.json`
- `sim/tools_make_hh_baseline.py`
- `sim/params/engines.yaml`, `sim/params/world_modes.yaml`, `sim/params/schema.yaml`
- `sim/kerala_sim/politics/sentiment.py`, `sim/kerala_sim/world/engines/politics.py`, `sim/kerala_sim/world/gate_c.py`
- `sim/tests/test_households.py`, `sim/ENGINES.md` (A-HH rows), `sim/steer/1954.yaml` (copy of the main session's draft, unchanged)

## What was built
See `sim/ENGINES.md` A-HH-1..19 and `sim/design/D13-households.md`. Mode: off to 1951, shadow 1952-53 (records nothing reads), native from 1954-01
(`params/world_modes.yaml`). Politics reads the engine's published values (`Households.pub`) only when it is native; a native invariant violation raises.

## Done when (result)
- flat inputs reproduce econ's 15-cell view to 1e-9: `test_flat_inputs_reproduce_econs_15_cells_to_1e9` (passes);
- HH-1..3 hold over a 1953 shadow replay (and 1952): `test_invariants_hold_over_a_year_of_shadow_replay`; kappa 1.03-1.06;
- 1952 and 1953 with the engine in shadow equal the same code with it off, month by month, indicators and all: `test_shadow_years_equal_the_engine_off`;
- the 1954 ensemble `sim/runs/_p1954_hh` (30 seeds, `gate_c ensemble ... --steer steer/1954.yaml`) ran; comparison in `collab/notes/hh-shadow-comparison-1954.md`;
- the full suite: see the report.

## Caveat found
Re-running the approved 1952 steering year in memory on this code (engine off) does not reproduce the committed `months.json` exactly (for example
`covert_ussr_lakh` 4.49 against 5.24 in 1952-01). It does so with the engine off and on, so it is not from this change; the parity claim tested is
shadow == off. The cause (a later change to covert/leaders, or a different run path) is not traced.

## Not done
- BT-HH real-mode backtest and the `sim-validator` review (T-0085).
- The census 1951 class anchor is in the yaml but `anchor_weight` is 0 (user decision).
- No emigrant stock; the tenant -> owner land-reform rate is empty until the catalogue has tenancy reform.

## Review
<!-- Claude fills this in -->
