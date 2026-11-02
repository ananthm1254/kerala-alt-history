# 1953 Builds Progress (T-0081)

## Item 1: The 1953 menus (E1, E3, E4)
- **Status:** Done
- **Files created/modified:**
  - `sim/params/negotiations/1953.yaml` (7 menus with base weights, effects; E4 IOC recognition dated fact)
  - `sim/tests/test_t0081_menus.py`
- **Tests passing:**
  - `pytest -q tests/test_canon_parity_B.py tests/test_parity_1951.py tests/test_t0081_menus.py` (5 passed)

## Item 2: Scheduled news for 1953
- **Status:** Done
- **Files created/modified:**
  - `sim/params/news_1953.yaml` (5 dated events: Stalin's death, Ceylon hartal, Andhra State, SRC terms, CPI Madurai)
  - `sim/kerala_sim/world/engines/politics.py` (load yearly news files into news_active)
- **Tests passing:**
  - Integration verified via world step; parity suite passes (5 passed)

## Item 3: Regional language movements (D2, D3)
- **Status:** Done
- **Files created/modified:**
  - `sim/params/regional_movements.yaml` (parameters for Tamil-taluk and Canara movements, news boosts, demand ladder)
  - `sim/kerala_sim/politics/parties.py` (added `contested_seats` to `Party`, `make_ttnc()`)
  - `sim/kerala_sim/politics/movements.py` (added `seats` restriction to `Movement` and `step`)
  - `sim/kerala_sim/politics/regional.py` (`ensure_seeded`, `step`, feeds, demand ladder, TTNC party and movement)
  - `sim/kerala_sim/world/engines/politics.py` (call `regional.step`, record indicators, A-RG1)
  - `sim/tests/test_t0081_regional.py` (6 tests: off before 1953, seeded 1953-01, TTNC 11 seats contest, news receptiveness boost, demand ladder proposal event, finite 1953-1956 run)
- **Tests passing:**
  - `sim/tests/test_t0081_regional.py` (6 passed)
  - Parity tests + menus + regional tests (11 passed)

## Item 4: Food price-equalisation account (C2)
- **Status:** Done
- **Files created/modified:**
  - `sim/kerala_sim/world/kits/ration.py` (`margin_lakh`, `equalisation_step`, `month_line` margin reporting)
  - `sim/kerala_sim/world/kits/deficit.py` (`apply_equalisation_to_subsidy`)
  - `sim/kerala_sim/world/engines/agriculture.py` (`ration_margin_lakh` indicator)
  - `sim/kerala_sim/world/engines/government.py` (`equalisation_account_lakh` tracking, `_ration_gain` price-cut offset, `_budget` equalisation step, A-EQ1)
  - `sim/tests/test_t0081_equalisation.py` (4 tests: kit logic, month_line margin/subsidy, agent price cut gain, 1953-1956 I-3 closed single-seed run)
- **Tests passing:**
  - `sim/tests/test_t0081_equalisation.py` (4 passed)
  - Parity tests pass (4 passed)

## Item 5: Five-year plan headline outlay (B4)
- **Status:** Done
- **Files created/modified:**
  - `sim/params/plan.yaml` (`outlay_growth_rate: 0.04`, `projection_years: 5`)
  - `sim/kerala_sim/world/kits/plan.py` (`compute_outlay` calculating 5-year public outlay and exact sector splits)
  - `sim/kerala_sim/world/engines/government.py` (`outlay_lakh` and `outlay_by_sector_lakh` computed in `_plan_post`, attached to `plan` from 1953-07, recomputed at 1956 review, event wording emitted on bus)
  - `sim/kerala_sim/world/gate_c.py` (added `outlay_lakh` and `outlay_by_sector_lakh` to digest `plan` entry, equalisation account, movements, TTNC seats in 1956)
  - `sim/tests/test_t0081_plan_outlay.py` (4 tests: absent before 1953-07, present from 1953-07, sums to total, recomputed at 1956 review, event wording)
- **Tests passing:**
  - `sim/tests/test_t0081_plan_outlay.py` (4 passed)
  - All T-0081 tests and parity tests pass (19 passed)

## Item 6: Ensemble
- **Status:** Done
- **Run command:**
  `cd sim; PYTHONPATH=. & C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe -m kerala_sim.world.gate_c ensemble runs/_p1953_built 30 15 --steer steer/1953.yaml`
- **Output:** `sim/runs/_p1953_built/` (summary.json, digest_seeds.json, seeds.json, forks.json, chosen.json)
- **Result:** 30 seeds ran cleanly from 1953-01 to 1956-12. The only halt across all 30 seeds was the 1956-02 general election. All digest metrics populated.

## Item 7: Full suite and final report
- **Status:** Done
- **Test suite:** `pytest tests -q -n auto --dist loadgroup` (886 passed in 286s).
- **Canon parity:** `pytest tests/test_canon_parity_B.py tests/test_parity_1951.py -q` (4 passed).
- **Assumptions:** Logged A-RG1..A-RG11, A-EQ1..A-EQ3, A-PL1..A-PL3 in `sim/ENGINES.md`.
- **Report:** Written to `collab/reports/T-0081.md`.

