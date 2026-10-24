# D4. The interaction matrix

`interaction_matrix.csv` (same folder) is the single list of what affects what across engines. It had 68 rows in its first version; the
13 urban rows U01–U13 (D9, approved 2026-10-24) bring it to 81.

| Column | Meaning |
|---|---|
| `id` | stable row id, used in tests and assumption notes |
| `from`, `to` | engine keys (target keys, D3 §2) |
| `via` | `channel <path>`, `event <kind>` or `post <flow kind>` |
| `effect`, `sign`, `form` | what moves, which way, and the functional form or the assumption id |
| `lag` | months |
| `anchor` | the data or analogue behind the size |
| `today` | `exists`, `partial` (with what is missing) or `missing` |
| `build` | the task that builds or fixes it (D8: A-*, B-*, C-*, D-<domain>, E-*) |

## The state today
| today | rows |
|---|---|
| exists | 12 |
| partial | 20 |
| missing | 49 (36 + the 13 urban rows) |

The rows marked `exists` are almost all inside the 1947–51 canon pipeline: food stress, inflation, strikes, firings
and K7 effects into politics. The economy, demography and public finance do not see each other's shocks.

## The seven loops the matrix must close (outline §4), as matrix paths
| Loop | Path through the rows |
|---|---|
| 1 Rain → government | C01 → A01/A02 → L02 → M01, L01/L04 → G03 |
| 2 Disease → population | C04 → H01 → H03, H04 → E03 → (next generation) |
| 3 Boom → industry | D01 → D02 → W01 → W02 → econ_m → H03 (urbanisation) |
| 4 Budget → election | F01 → E01/E02 → H05 → G04 |
| 5 Gulf → prices | N03 → MG02 → M05/MG01 → prices → D04 |
| 6 Land reform → politics | G01 → G02 → (land engine) → hh income → S01/G05 |
| 7 Neighbours → Kerala | WD01/N02 → N04/N03 → prices, migration → M01 |

## Channel tests
Each row with a `form` gets one test in `sim/tests/test_channels.py` (task A-8):
1. Build a small World with the two engines, with the `from` side perturbed by a set amount: rain −30%, a 20,000
   person strike for 10 days, a 10% CPI rise, and so on.
2. Check that the `to` side moves with the declared `sign`, within the order of size the row's anchor gives.

A row cannot be marked `exists` without a passing test. `world check --coupling` reports:
- channels with no reader;
- reads with no row;
- rows whose test is missing.

## Growing the matrix
- Adding an engine means adding its rows first, in the task spec, before the code.
- Removing a row needs a note in the decision log saying why the effect does not matter (SPEC §1 triage).
