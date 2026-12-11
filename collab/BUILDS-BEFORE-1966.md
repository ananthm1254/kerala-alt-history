# Builds and fixes before the 1966 year

Items carried from `collab/BUILDS-BEFORE-1965.md` and found while running 1965 go in this list, for the build session (skill year-builds)
before the 1966 year starts.

## A. Carried from 1965
| # | What | Why | Source |
|---|---|---|---|
| A6 | **The Food Security Corporation as a company:** its own stock and working capital, depots by taluk, the shops' commission and procurement (1965 A6, 1964 A7). Not built in the 1965 build session (wave 4b took A11, A10, A9). | The ration's books. | 1965 A6 |
| A9b | **Local bodies v2 calibration** from Hydrogen's answer to `collab/core-v3/gemini/prompts-2026-12-07-local-bodies.md` when the user brings it: the heads' rates and bases, grant split, collection, payroll shares in `local_bodies.toml`. | v2 runs on Neon's design estimates. | 1965 A9 |
| A11b | **Income tax data:** Kerala's or Travancore-Cochin's assessees and yield by income class, 1960-65 (researcher), to revisit `tax.pit.sigma_mult` (kept at 1.0, user 2026-12-08) and the residue of other direct taxes. | The slabs carry about 2% of the flat yield on the engine's incomes. | 1965 A11 |
| A4 | **The anti-overheating package, parts B and C:** the wage-productivity pact, managed appreciation, the export working-capital carve-out and `plan.overheat_cut` (1965 A4, 1964 A6 rest). Deferred unless requested (user, 2026-12-08). | Inflation late in a boom. | 1965 A4 |
| D1 | **Division restructuring study** (user, 2026-12-06; carried again, deferred unless requested, user 2026-12-08). See `collab/BUILDS-BEFORE-1963.md` D1. | Method. | 1965 D1 |
| C1 | **`test_mode0_bit_identical_60m` fails at HEAD before wave 4b** (`plain` 1965-04, `shocks7` 1965-03, approval): a 1965-01 politics lever from wave 2 (F1/F2, `politics.food_distress_w`, `politics.unrest_plain_on`, `strain.reshuffle_calm`, ...) is not in the test's `BUILDS_1965_OFF`. Add them there. | Suite health. | 1965 wave 4b check |
| C2 | **Ten older suite failures** (1965 wave 5 full suite, 2026-12-11; not caused by the 1965 builds: nine fail the same way at 995299f7, before wave 1). `test_core_v3_1963_py_builds`: a16 (the Senate split, canara 3 against 4: Act 22's change), a9 (the halt card lacks "Draft budget"), a13 (year_annual 1962 GDP 761.92 against 758.91 crore; the 1962 run dir was rewritten 2026-12-07). The off-path tests `test_core_v3_plan_v2`, `_pf`, `_labour_pool` and `_r12cores`. `test_core_v3_labour_adapt::test_red_flag_no_runaway_drift`. `test_core_v3_1963_rust_builds` t2_t3 and t7. Most look like stale references or thresholds after later builds; review each (fix the test's off-list or reference, or log a fault). No bisect (light testing). | Suite health. | 1965 wave 5 |
| C3 | **`tools/audit_year_levers.py` calls `health.recal_m`/`recal_f` 1965-01 "inert"**, but `year.SYNC_CHANGES` carries them into the approved pickle at the start, so E1 does fire. Teach the audit about `SYNC_CHANGES`. | A misleading audit row. | 1965 wave 5 |
| C4 | **Two household-tax lines:** `pit_hh_tax` (the A11 block: slabs, agricultural tax and residue, about Rs 1,350 lakh in 1966) and `rev_hh_tax` (the Treasury's line, about Rs 850 lakh) are on different bases. The slabs move the second and not the first (options-1965 E3). Reconcile or label them in the packs. | Pack figures that disagree (as 1965 E6). | 1965 wave 5, E3 |
| C5 | **Hospital beds commissioned in 1965:** the look-ahead's Plan ledger gives about 8,200 beds in one year. Check `plan_hospital_beds_added` against the Third Plan's health targets before the chronology names it. | Plausibility. | 1965 wave 5, E5 |

## Status
| # | Status |
|---|---|
| C1 | Done (1965 wave 5, 2026-12-11): the 1965-01 switches of waves 1-4 (B3 hold, E1, B2, F1-F6, A1, A2, A3, A5, A9, A10) added to `BUILDS_1965_OFF`; both params pass. |
