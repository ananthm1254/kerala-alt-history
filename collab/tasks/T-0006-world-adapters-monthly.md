status: open
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude
depends: T-0005 merged

# T-0006: World adapters for the monthly W0 blocks (climate, agriculture, money, population, festivals)

## Goal
Wrap the existing monthly engines in `sim/kerala_sim/monthly/` as World engines, each with native, import and
handover behaviour, without changing the wrapped code. Proof: a native World run of Aug 1947 – Dec 1948 equals the
approved months exactly, as `econ/legacy.py` already shows for its own replay.

## Scope
- `sim/kerala_sim/world/engines/climate_m.py`
- `sim/kerala_sim/world/engines/agriculture.py`
- `sim/kerala_sim/world/engines/money.py`
- `sim/kerala_sim/world/engines/population.py`
- `sim/kerala_sim/world/engines/festivals.py`
- `sim/params/engines.yaml` (add entries)
- `sim/params/world_modes.yaml` (add these keys to the 1947–48 import row)
- `sim/params/population_interim.yaml`
- `sim/tests/test_world_monthly.py`

Do **not** edit `sim/kerala_sim/monthly/*.py` or `sim/kerala_sim/econ/legacy.py`; import them.

## Spec (keys, owned paths, what each does)
| Key | Writes | Native `step` | `load_canon` (import) | `handover` |
|---|---|---|---|---|
| `climate` | `climate.month` (dict as `economy_m.climate_month`) | `economy_m.climate_month(y, m)` | copy `record["climate"]` | nothing (stateless) |
| `population` | `population.total` (persons) | **interim**: monthly linear interpolation between annual anchors in `population_interim.yaml` (A-DM1 for 1947–48, exactly as `econ/legacy.py` does; 1949 anchors from `kickoff-1949-preview-s1949/kickoff.json` if the file has them; register the rule as A-WO1 in the module docstring). Replaced by `demography` v2 in P3 | the same interpolation (canon months do not store population) | nothing |
| `agriculture` | `agriculture.food` (dict as `food_month`), `agriculture.harvests`, `agriculture.fs` (`FoodState`) | `economy_m.food_month(fs, y, m, pop, harvests)` with `crop_outcome` for harvests, in the same order as `econ/legacy.py` | copy `record["food"]`; keep `fs` in step by replaying `food_month` (so handover is exact) | ensure `fs` and `harvests` equal the replayed values at the last canon month |
| `money` | `money.month` (dict as `money_month`), `money.ms` (`MoneyState`) | `economy_m.money_month(ms, y, m, premium)` where `premium` is `agriculture.food["open_market_premium"]`; the Reserve Bank opens January 1948 as in `econ/legacy.py` | copy `record["money"]`, replay `ms` | as agriculture |
| `festivals` | `festivals.month` (list of festival dates in the month) | `monthly/festivals.py` for the month | the same (dates are computed, not drawn) | nothing |

Indicators each adapter returns: the same column names the canon `indicators.csv` uses for these quantities
(`cpi_1939_100`, `wpi_india_1939_100`, `cpi_yoy`, `inr_per_krs`, `rice_stock_months`, `rice_imports_t`,
`rice_open_market_premium`, `rbk_notes_crore`, `rain_pct_normal`, `population_m`). Check which of these the canon
`months.json` `indicators` dict carries and match it exactly.

## Done when
- Test 1 (native parity): run the World natively 1947-08..1948-12 with only these five engines; for every month the
  `climate`, `food` and `money` dicts equal `econ.legacy`'s replay (`LegacyResult.months`) exactly (`==` on floats).
- Test 2 (import → native handover): import 1947-08..1948-06, then native 1948-07..1948-12 (override modes in the
  test); results equal Test 1's months 1948-07..12 exactly.
- Test 3: the five engines' order from `order.py` is climate, population, agriculture, money (festivals anywhere).
- The full suite passes.

## Checks to run
- From `sim/`: `..\.venv\Scripts\python.exe -m pytest tests -q`

## Context to read first
- `sim/kerala_sim/world/README.md`, `contract.py`, `canon.py`
- `sim/kerala_sim/monthly/economy_m.py`, `sim/kerala_sim/monthly/festivals.py`
- `sim/kerala_sim/econ/legacy.py` (the reference loop) and `sim/tests/test_econ.py` (its parity test)

## Review
