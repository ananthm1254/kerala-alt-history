# Cutover (sim/kerala_sim/core_v3/cuts.py and export.py)

**Switch:** none (the cut is a build argument: `build(cut=...)`). **V3 numbers:** V3-1 (raking the cells), V3-73 (the cut as a
parameter and the cut overlays), V3-264 (the `v3:YYYY-12` cut kind). **Design source:** `collab/core-v3/BRIEF.md` stage 1 and section 13.

## Purpose
Turn an approved state into the first month of a v3 run. For the World engine's years (to 1961) this means exporting the approved World
into a `V3State`. From 1963 it means loading v3's own approved December `Sim`.

## Model
- Iterative proportional fitting (raking, `export.rake`): the 450 household cells' persons, incomes and consumption are fitted to the
  World's margins (division, settlement, community, class totals). The World keeps only aggregates (V3-1).
- Stock-flow balance sheet: the ledger positions (`export._ledger_positions`) come from the World's accounts, so every instrument's row
  sums to zero at the cut.
- Cut overlays (V3-73): calibration values that belong to a cutover month are applied as dated lever changes from the cut label.

## State it keeps
| Where | What |
|---|---|
| `state.marks` | the World's values at the cut (for the round-trip and cutover checks) |
| `state.cal` | calibration constants derived at the cut (each core's `calibrate`) |
| `sim/core_v3_out/state_<cut>.pkl` | the cached export (the default cut keeps its pre-V3-73 file name) |

## How it works
1. `cuts.cut_of(sim)` gives the cut label (`1961-12` by default; `1960-12` reruns 1961; `v3:YYYY-12` loads an approved v3 year).
2. World cut: `export.export_state(cut)` loads the approved World (`load_world`), takes the 1961 monthly flows from that run's
   `months.json` and `indicators.csv` (`_flows_1961`, `_indicators`), builds the population bands (`_bands`) and the ledger, and rakes
   the cells: for each margin set (axes, target), `x <- x * target / sum_over_other_axes(x)`, repeated until the margins match.
3. `cuts.apply_overlay` sets the cut-specific calibration levers from the cut label.
4. v3 cut: `cuts.load_v3_cut` unpickles `sim/runs/v3-approved/YYYY-12/sim.pkl` (the whole `Sim`, with its levers, history and
   political state). The sim keeps the World cutover label for the cores that key on it.
5. `tick.build` calls each core's `calibrate` once (World cuts only); the first `step` is the cut's next month.

## Inputs
| From | What |
|---|---|
| the approved World run | the state, `months.json`, `indicators.csv` |
| `sim/runs/v3-approved/` | the approved v3 pickles |
| `core_v3.yaml` | `export.*` levers (for example `export.direct_tax_class_share`, settlement income and participation shares) |

## Outputs
A `V3State` (World cut) or a `Sim` (v3 cut).

## Levers
The `export.*` calibration levers of the raking, for example `export.direct_tax_class_share` = [0.47272, 0.00074, 0.04465, 0.01485,
0.07118, 0.39585] by class. Full list: `python tools/v3_levers.py "^export\.(direct|settlement|participation)"`.

## Calibration and data
The World's approved 1961 state and run. The cut is level-neutral: v3 December 1960 equals the World's
(`collab/core-v3/RERUN-1961.md` section 9, corrected 2026-11-23. An earlier line in that file says 1.9% below; the correction
supersedes it).

## Tests
`sim/tests/test_core_v3_export.py` (6: the margins match, the ledger balances, the round trip), `test_core_v3_cut.py` (3: the 1960-12
cut, overlays, the default cut bit-identical), `test_core_v3_year.py` (the v3 cut loads after approve).

## Known faults, held items and policy decisions
- Policy decision: the approved pickles are the only copy (not in git).
- Quirk: a fresh worktree has no `sim/core_v3_out/`; make it and copy the cached pickles in, or the first build re-exports.
