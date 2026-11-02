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
- **Status:** Pending

## Item 6: Ensemble
- **Status:** Pending

## Item 7: Full suite and final report
- **Status:** Pending
