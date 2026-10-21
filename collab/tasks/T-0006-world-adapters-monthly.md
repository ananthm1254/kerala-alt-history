status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude (rewritten after T-0005 was merged, with a recipe Claude checked to reproduce 1947–49 exactly)

# T-0006: World adapters for climate, population, agriculture, money and festivals

## Read this first: how to work on this task
- **Follow this file literally.** File names, class names, state paths, formulas and tests are given. Do not rename,
  add features or redesign. If something is wrong or impossible, stop and write `BLOCKED: <reason>` as the first line
  of your report (AGENTS.md rule 6).
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0006`, branch `agy/T-0006`. **Never read, write, `cd`
  into or run anything inside `C:\Users\anant\OneDrive\...`.**
- **Python:** `C:\Users\anant\kerala-agy\wt\T-0006\.venv\Scripts\python.exe`; run tests from
  `C:\Users\anant\kerala-agy\wt\T-0006\sim`. Never `pip install`.
- **Before you start**, run the suite and note the count (it should be `125 passed`):
  `cd C:\Users\anant\kerala-agy\wt\T-0006\sim; ..\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`
- **Do not edit** anything in `sim/kerala_sim/monthly/`, `sim/kerala_sim/econ/`, `sim/periods/`, `sim/runs/`, or the
  World core files (`contract.py`, `state.py`, `runner.py`, `modes.py`, `registry.py`, `order.py`, `canon.py`). Import
  them. Canon run folders are read-only.
- **Exact means exact.** The parity tests compare floats with `==`. Do not round, do not reorder arithmetic, do not
  "simplify" the formulas below. Claude has already checked that this recipe reproduces the approved months with
  zero differences.
- Commit on your branch at the end: `T-0006: monthly adapters`.

## Goal
Wrap the existing monthly engines (`sim/kerala_sim/monthly/economy_m.py`, `festivals.py`) as World engines with
native, import and handover behaviour. Proof: a native World run from 1947-08 to 1949-12 reproduces the approved
`climate`, `food` and `money` blocks of `month-1947-1948-s1948` and `month-1949-s1949` exactly.

## Scope (the only files you may create or change)
- `sim/kerala_sim/world/engines/climate_m.py`
- `sim/kerala_sim/world/engines/population.py`
- `sim/kerala_sim/world/engines/agriculture.py`
- `sim/kerala_sim/world/engines/money.py`
- `sim/kerala_sim/world/engines/festivals.py`
- `sim/params/population_interim.yaml`
- `sim/params/wpi_anchors.yaml`
- `sim/params/engines.yaml` (add 5 lines)
- `sim/params/world_modes.yaml` (edit the import rule only)
- `sim/kerala_sim/world/README.md` (add a section "Monthly adapters")
- `sim/tests/test_world_monthly.py`
- (plus the task status line and `collab/reports/T-0006.md`)

## The recipe Claude checked (this reproduces 1947-08..1949-12 with 0 differences)
```python
from kerala_sim.monthly import economy_m as eco
eco.WPI_ANCHORS.update({"1949-03": 378.0, "1949-08": 380.0, "1949-12": 391.0})   # the 1949 canon anchors
pop0 = 16.31e6 * (1 - 0.0244 * 4.5 / 12)                                          # 15 Aug 1947 (A-DM1)
pop1 = sum(kickoff-1948-preview-s1948/kickoff.json ["demography"]["jan1949"].values())   # 1 Jan 1949
pop50 = sum(kickoff-1949-preview-s1949/kickoff.json ["demography"]["jan1950"].values())  # 1 Jan 1950
fs, ms, hv = eco.FoodState(), eco.MoneyState(), {}
for (y, m) in months 1947-08 .. 1949-12:
    for c in eco.CROPS:                         # harvest outcomes, computed lazily, never recomputed
        for s in range(1947, y + 2):
            if (c, s) not in hv: hv[(c, s)] = eco.crop_outcome(c, s)
    cl = eco.climate_month(y, m)
    pop = pop0 + (pop1 - pop0) * ((y * 12 + m) - (1947 * 12 + 8)) / 17   if y < 1949
          pop1 + (pop50 - pop1) * (m - 1) / 12                            if y == 1949
    food = eco.food_month(fs, y, m, pop, hv)
    if (y, m) == (1948, 1): ms.rbk_open = True
    mo = eco.money_month(ms, y, m, food["open_market_premium"])
    # canon months.json[label]["climate"] == cl, ["food"] == food, ["money"] == mo   (every key, ==)
```
(In the check the 1949 anchors were added at January 1949; adding them at the start gives the same 1947–48 values
because every 1947–48 month lies before the first 1949 anchor. Test 1 below proves it.)

## Files to write

### 1. `sim/params/wpi_anchors.yaml`
```yaml
# India's wholesale price index (Economic Adviser, Aug 1939 = 100): monthly anchors, linear between (np.interp),
# held flat after the last one. A-K3 (1947-48) and the 1949 canon anchors (periods/y1949_canon.py WPI_1949).
# Interim: replaced by the world-driver library (sim/BUILD-PLAN.md P2-3) once T-0010's series are reviewed.
"1947-01": 290.5
"1947-11": 302.0
"1947-12": 314.2
"1948-07": 390.1
"1948-12": 376.0
"1949-03": 378.0
"1949-08": 380.0
"1949-12": 391.0
```
Before writing it, open `sim/kerala_sim/monthly/economy_m.py` and `sim/periods/y1949_canon.py` and confirm the eight
values are exactly these (they are `WPI_ANCHORS` and `WPI_1949`). If any differs, use the file's value and say so.

### 2. `sim/params/population_interim.yaml`
```yaml
# Interim monthly population (A-WO1) until demography v2 (sim/BUILD-PLAN.md P3). Persons.
# 1947-08..1948-12: linear from aug1947 to jan1949 over 17 months (A-DM1, as econ/legacy.py and the 1947-48 canon).
# 1949-01..1949-12: linear from jan1949 to jan1950 over 12 months (as the 1949 canon).
# After the last anchor: grow at the last year's rate (jan1950 / jan1949), compounded monthly (A-WO1; weak).
aug1947: {formula: "16.31e6 * (1 - 0.0244 * 4.5 / 12)"}
jan1949: {run: kickoff-1948-preview-s1948, key: [demography, jan1949]}      # sum of the dict's values
jan1950: {run: kickoff-1949-preview-s1949, key: [demography, jan1950]}      # sum of the dict's values
```
In code, compute `aug1947` as the float expression `16.31e6 * (1 - 0.0244 * 4.5 / 12)` exactly (do not parse the
string with eval; just write the expression in Python and keep the yaml as documentation of it).

### 3. Engines (one file each; subclass `kerala_sim.world.contract.BaseEngine`)
State paths, behaviour by mode, and the `Result` each returns:

**`climate_m.py` → `class ClimateMonthly`**: `key = "climate"`, `cadence = {"M"}`, `writes = ("climate.month",)`.
- `step`: `cl = eco.climate_month(tick.year, tick.month)`; `world.put("climate.month", cl, self.key)`; return
  `Result(indicators={"rain_mm": cl["rain_mm"], "rain_pct_normal": round(100 * cl["ratio"])})`. (Check the canon
  indicators: if `rain_pct_normal` in `months.json` is computed differently, copy that computation and say how.)
- `load_canon`: `world.put("climate.month", canon.month(tick.label).record["climate"], self.key)`; return `Result()`.

**`population.py` → `class PopulationInterim`**: `key = "population"`, `writes = ("population.total",)`.
- A helper `population(y, m) -> float` implementing the yaml rules exactly (the formulas in the recipe; for
  `y >= 1950`: `pop50 * (pop50 / pop1) ** (((y - 1950) * 12 + (m - 1)) / 12)`).
- `step` and `load_canon` both: `world.put("population.total", population(y, m), self.key)`; `step` returns
  `Result(indicators={"population_m": round(pop / 1e6, 3)}, assumptions=["A-WO1"])`; `load_canon` returns `Result()`.
- Register A-WO1 in the module docstring: "Interim monthly population: linear between approved annual anchors; after
  1 Jan 1950 the 1949 growth rate continues. Replaced by demography v2."

**`agriculture.py` → `class Agriculture`**: `key = "agriculture"`, `reads = ("population.total",)`,
`writes = ("agriculture.food", "agriculture.harvests", "agriculture.stock_t")`.
- Holds `self.fs = eco.FoodState()` and `self.hv = {}` on the engine object (not in World state: they are Python
  objects). `agriculture.harvests` in state is a plain dict `{f"{crop}-{season}": outcome_dict}` for saving.
- `step`: fill `self.hv` lazily exactly as the recipe; `food = eco.food_month(self.fs, y, m, pop, self.hv)` with
  `pop = world.get("population.total", self.key)`; put `agriculture.food` (the dict), `agriculture.stock_t`
  (`self.fs.stock_t`), `agriculture.harvests`; return `Result(indicators={"rice_stock_months": food["stock_months"],
  "rice_imports_t": food["imports_t"], "rice_open_market_premium": food["open_market_premium"]})` (check how the canon
  `indicators` round these and copy that rounding).
- `load_canon`: put `agriculture.food = record["food"]` and `agriculture.stock_t = record["food"]["stock_t"]`;
  also fill `self.hv` lazily (so handover has it); return `Result()`.
- `handover(world, tick, canon)`: rebuild `self.fs` from the **last imported month** (the month before `tick`):
  `self.fs = eco.FoodState(); self.fs.stock_t = <that month's record["food"]["stock_t"]>`. Leave the other
  `FoodState` fields at their defaults (`imports_ytd_t` is never read by `food_month`).
- `save(folder)`: write `fs.json` with `stock_t, ration_share, rationing, imports_ytd_t`; `load(folder)`: read it back.
  The harvests are recomputed lazily, so they need no saving.

**`money.py` → `class Money`**: `key = "money"`, `reads = ("agriculture.food",)`, `writes = ("money.month",)`.
- In `init`: load `sim/params/wpi_anchors.yaml` and `eco.WPI_ANCHORS.update(<those values>)` (the module keeps its
  anchors in a global; this is the interim way, note it in the docstring). Holds `self.ms = eco.MoneyState()`.
- `step`: `if (y, m) >= (1948, 1): self.ms.rbk_open = True`;
  `mo = eco.money_month(self.ms, y, m, world.get("agriculture.food", self.key)["open_market_premium"])`;
  put `money.month`; return indicators `cpi_1939_100`, `wpi_india_1939_100`, `inr_per_krs` (1.0),
  `rbk_notes_crore` (copy the canon rounding), and `cpi_yoy` when 12 earlier months exist (keep a list of past CPI
  values on the engine; `cpi_yoy = cpi / cpi_12_months_ago - 1`, rounded as canon).
- `load_canon`: put `money.month = record["money"]`; append `record["money"]["cpi_kerala"]` to the CPI history.
- `handover`: rebuild `self.ms` from the last imported month's records: `cpi = money["cpi_kerala"]`,
  `wpi_prev = money["wpi_india"]`, `premium_prev = food["open_market_premium"]`,
  `notes_kerala_crore = money["rbk_notes_crore"]`, `bank_rate = money["bank_rate"]`,
  `rbk_open = (last month >= 1948-01)`.
- `save`/`load`: `ms.json` with the MoneyState fields and the CPI history.

**`festivals.py` → `class Festivals`**: `key = "festivals"`, `writes = ("festivals.month",)`.
- `step` and `load_canon`: `d = festivals.year_dates(y)` (look at its return value); keep the entries whose date falls in
  this month; put `festivals.month` as a list of `{"name": ..., "date": "YYYY-MM-DD"}`; return `Result()` (no events:
  writers use them). Same in both modes.

To find "the last imported month" in `handover`, use the label before `tick.label` (write a helper
`prev_label(label)` in each module or in a small shared function inside `agriculture.py` that `money.py` imports) and
`canon.month(prev)`.

### 4. `sim/params/engines.yaml`: add after `canon`, in this order
```yaml
- {key: climate,     module: kerala_sim.world.engines.climate_m,   class: ClimateMonthly,   enabled: true}
- {key: population,  module: kerala_sim.world.engines.population,  class: PopulationInterim, enabled: true}
- {key: agriculture, module: kerala_sim.world.engines.agriculture, class: Agriculture,      enabled: true}
- {key: money,       module: kerala_sim.world.engines.money,       class: Money,            enabled: true}
- {key: festivals,   module: kerala_sim.world.engines.festivals,   class: Festivals,        enabled: true}
```

### 5. `sim/params/world_modes.yaml`
Change the first rule to `{years: "1947-1949", engines: [canon, climate, population, agriculture, money, festivals],
mode: import}`. Nothing else.

### 6. README section "Monthly adapters"
A table of the five engines (key, owns, native, import, handover) and one line saying that WPI anchors and population
are interim until P2 and P3.

## Tests: `sim/tests/test_world_monthly.py`
Use `runner.make_world(seed=1, only=[...], modes=Modes([...], default=...))` with explicit modes, `canon_source=
CanonSource()` where import is used, and `calendar_fn=lambda y, m: []`. Load canon records from
`paths.RUNS / "month-1947-1948-s1948" / "months.json"` and `.../month-1949-s1949/months.json` (encoding utf-8).
**Important:** `Money.init` changes the global `eco.WPI_ANCHORS`. In a pytest fixture, save
`dict(eco.WPI_ANCHORS)` before each test and restore it after (`eco.WPI_ANCHORS.clear(); eco.WPI_ANCHORS.update(saved)`),
so other test files are not affected.
```python
KEYS = ["climate", "population", "agriculture", "money"]
def test_order():                      # order of make_world(only=KEYS+["festivals"]) puts climate/population before
                                       # agriculture before money
def test_native_parity_1947_1949():    # all modes native; run 1947-08..1949-12; for every month and every key of the
                                       # canon climate, food and money dicts: world.history state values == canon.
                                       # Capture the values per month: after each step_month, read
                                       # world.state["climate"]["month"], ["agriculture"]["food"], ["money"]["month"]
                                       # (run month by month with runner.step_month in a loop, Tick(y, m)).
def test_native_matches_legacy():      # native 1947-08..1948-12 equals econ.legacy.run_1947_48().months climate/food/
                                       # money exactly
def test_import_then_native_1948():    # import 1947-08..1948-06, native 1948-07..1949-12 (Modes rules by years);
                                       # every native month equals canon exactly (handover rebuilt FoodState/MoneyState)
def test_import_then_native_1949():    # import 1947-08..1948-12, native 1949-01..1949-12; equal canon exactly
def test_population_formula():         # population(1947, 8) == pop0; population(1949, 1) == pop1;
                                       # population(1950, 1) == pop50; population(1951, 1) == pop50 * pop50 / pop1
def test_festivals_month():            # festivals in 1949-09 include Onam (check festivals.onam(1949) month)
def test_save_load_agriculture_money(tmp_path):  # run native 1947-08..1948-03, world.save; load into new engines;
                                       # run 1948-04 on both the original and loaded worlds: identical food and money
def test_wpi_restored():               # after a test that ran Money, eco.WPI_ANCHORS equals the module's original
                                       # (the fixture works)
```

## Done when
- All tests pass and the full suite passes (125 + 9 = 134).
- `..\.venv\Scripts\python.exe -m kerala_sim.world rerun 1949 --no-log` still completes (the import row now includes the
  five engines). Leave the run folder it writes untracked and say so in the report.
- The report lists the rounding you copied for each indicator and anything you had to interpret.

## Checks to run (from `C:\Users\anant\kerala-agy\wt\T-0006\sim`)
- `..\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`
- `..\.venv\Scripts\python.exe -m kerala_sim.world rerun 1949 --no-log`
- `git -C C:\Users\anant\kerala-agy\wt\T-0006 status --short`

## Context to read first (only these)
- `sim/kerala_sim/world/README.md`, `contract.py`, `runner.py` (`step_month`, `make_world`), `canon.py`,
  `engines/canon_record.py`, `engines/toy.py`
- `sim/kerala_sim/monthly/economy_m.py` (whole file), `sim/kerala_sim/monthly/festivals.py` (`year_dates`)
- `sim/kerala_sim/econ/legacy.py`
- `sim/periods/y1949_canon.py`: only the lines defining `WPI_1949` and the 1949 monthly loop (search for
  `eco.food_month`), to see how the canon computed its indicators and their rounding
- `sim/tests/test_world_canon.py` (test style)

## Review
Merged 2026-10-22 by Claude. To spec; parity tests compare the World state with the canon records by `==` for every
month 1947-08..1949-12, natively and after import/handover. 134 tests pass. Interim pieces (WPI anchors in a global,
population A-WO1) stay until P2/P3.
