# Builds and fixes before the 1961 year

The fixes and builds found while running 1960 go in this list, to be picked up in a build session (skill year-builds) **before the
1961 year starts**. The year session adds items as it finds them and finalises the list at approval (skill year-approve).
- The detail and history of each item: the 1960 halts file and run review, when they exist.
- A build session works down this file. For each item it marks the status here, logs any assumption in `sim/ENGINES.md`, adds a test,
  and runs the full suite once at the end.

## A. Must be done before the 1961 run
| Item | What | Why it matters in 1961 | Source |
|---|---|---|---|
| A1 | **Pay the panchayat land-revenue grant:** `localgov.grant.land_revenue_share` is 0.1 from 1961-04 (Act 12 of 1959) but moves no money. A government head and a government-to-local transfer | the grant starts 1 April 1961 | D44, A-LBD-23 |

## B. Halt machinery (the next year's halts depend on them)
| Item | What | Source |
|---|---|---|

## C. Smaller and later
| Item | What | Source |
|---|---|---|
| C1 | Bank resolution (`B-bank-resolution`) | 1960 builds C1 (Q7) |
| C2 | One owner each for unemployment and poverty (labour against econ; the household cells against econ) | 1960 builds C2 (R8) |
| C3 | Seed variation does not reach the economy (identical bands): a design question for the user (stochastic weather and prices, or accept) | 1960 builds C3 |
| C4 | Registry death dates for office-holders, so the office-dead check runs (research) | 1960 builds C4 (R12) |
| C5 | Readers for the taxation engine's `tax.links.prices` and `tax.links.politics` outputs (published, unread), before either link is dated | D43, A-TXE-8 |
| C6 | Taxation calibration review: PIT+CIT compliance 4.4 on the modelled base, and the land-tax base (108 lakh modelled against a 747 lakh head), before `tax.links.budget` is dated | D43, A-TXE |
| C7 | Senate duplicate seats (to 1962, the next renewal) | 1960 builds C6 |
| C8 | **Seat literacy is at 2011 level:** the seats' `literacy` column (A-PO-G1) is not rescaled to the society engine's adult literacy (1959 seats mean 93%, minimum 80%, against about 62-64%). The electorate reads it in the middle-class share (`electorate.py`, `0.03 * literacy`) and as the fallback when a division's stratum literacy is missing, so it may move results slightly. Rescale it to the society engine each year, keeping the 2011 spread (the atlas does this for display, A-AT-3) | atlas, 2026-11-21 |
| C9 | **Local-body figures without spread:** sex ratio (1,000), household size (5.5) and the age bands are the same in every body; income per head varies almost only between divisions (household cells are division by settlement class). Give them a within-division pattern (census 1961/2011 by taluk) | atlas, 2026-11-21 |
| C10 | **Two populations for one place:** local-body population differs from the politics engine's seat population rolled up to taluks (Kozhikode 792k against 656k in 1959). One owner for population by taluk, or a reconciliation step | atlas, 2026-11-21 |
| C11 | **Two stale tests** (found by the 1960 kickoff fix suite, 2026-11-21; fail on main without the fix): `test_params_tree.py::test_load_all` counts 36 levers outside the fiscal, payroll, prod, finance and acts prefixes against 1,281 now in the tree (the count needs a rule, not a number); `test_world_big.py::test_handover_mid_span_refused` hits `NotImplementedError` (contract.py:114). Update or retire each | 1960 kickoff |

## D. Method and housekeeping
- **D1. Two stale tests**, failing before the 1960 builds too (checked on the pre-build commit 5bdb7f4d): `test_params_tree.py::test_load_all`
  counts the non-fiscal params as 36, but the tree now holds every lever file (1,213 before the builds, 1,280 after); bring its count to
  the design (by file or prefix), without loosening what it checks. `test_world_big.py::test_handover_mid_span_refused` stops at
  `acts: no import mode` before reaching the handover refusal it tests.
- **D2.** `test_world_steer.py` (3 tests) needs the canon runs folder: in a fresh worktree it fails on a missing `budget_1124.json`.

## Status
| Item | Status |
|---|---|
