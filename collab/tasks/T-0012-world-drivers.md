status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude
parallel: dispatched after T-0011 or T-0013 finishes (shares two YAML files with T-0011; Claude merges them)

# T-0012: World-driver library: real prices into the World from 1950 (P2-3, first part)

## Read this first: how to work on this task
- **Follow this file literally.** Every file, function name, signature, YAML key and test name below is fixed. Do not
  rename, merge or "improve" them. If something is wrong or impossible, stop and write `BLOCKED: <reason>` as the
  first line of your report (AGENTS.md rule 6). Do not design around a problem.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0012`, branch `agy/T-0012`. **Never read, write, `cd`
  into or run anything inside `C:\Users\anant\OneDrive\...`.**
- **Python:** `C:\Users\anant\kerala-agy\wt\T-0012\.venv\Scripts\python.exe`; run tests from
  `C:\Users\anant\kerala-agy\wt\T-0012\sim`. Never `pip install`.
- **Before you start** run the full suite from `sim`: `..\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`
  and write the number in your report (157 if no other task has merged; it may be higher).
- **Read-only:** everything under `sim/runs/`, `state/`, `timeline/`, `sim/periods/`, and the two data files
  `sim/data/manual/india_macro_1948_1960.csv` and `world_prices_1948_1960.csv` (never edit data to make a test pass).
- **Do not touch `sim/kerala_sim/econ/`** in this task (the econ engine's own drivers move later, in a separate task).
- Commit on your branch at the end with the message `T-0012: world drivers`.

## Goal
In the World, India's wholesale price index (which drives Kerala's CPI through `monthly/economy_m.py`) comes from a
hand-made list of anchors that stops at December 1949 (`sim/params/wpi_anchors.yaml`), so every native month from
1950 has flat prices and no Korean-War boom. Task T-0010 put the real series into two CSV files. This task writes one
loader for those files, `sim/kerala_sim/world/drivers.py`, with three rules:
1. **Approved canon wins up to 1949-12**: the 1947-49 WPI path must stay bit for bit what it is now.
2. **Real data after that**, from the CSVs, with a written rule for gaps and for the 1952-53 change of base.
3. **Alternate-world changes only through an override file** (`sim/params/driver_overrides.yaml`), every use logged.
It also adds a small `drivers` engine that puts the month's drivers into World state, and makes the `money` engine use
the new WPI and report the dollar rate in native months.

## Scope (the only files you may create or change)
- `sim/kerala_sim/world/drivers.py` (new)
- `sim/params/drivers.yaml` (new; content below, copy exactly)
- `sim/params/driver_overrides.yaml` (new; content below, copy exactly)
- `sim/kerala_sim/world/engines/drivers_m.py` (new)
- `sim/kerala_sim/world/engines/money.py` (only the changes in step 5)
- `sim/params/engines.yaml` (one line, step 6)
- `sim/params/world_modes.yaml` (one line, step 6)
- `sim/params/wpi_anchors.yaml` (only its comment lines: say it now holds the canon anchors to 1949-12, read by
  `world/drivers.py`; the values do not change)
- `sim/tests/test_world_drivers.py` (new)
- plus the task status line and `collab/reports/T-0012.md`

## Facts about the data (check them yourself before coding)
- Both CSVs have columns `series,period,value,unit,currency,market,source,url,tag,note`. `period` is one of: a month
  `"YYYY-MM"` (7 characters), a calendar year `"YYYY"` (4), or an Indian fiscal year `"YYYY-YY"` (April to March, e.g.
  `"1952-53"`; 7 characters but the part after the dash is 2 digits that are not a month: tell it apart from a month
  by `int(period[5:]) > 12` **or** by the row's note containing "fiscal year"; use the note test first, then the
  number test, and raise ValueError if they disagree).
- A series can have several units or markets (e.g. `rubber_rss1` has Singapore Straits cents and New York US cents;
  `india_wpi` has `index 1939=100` and `index 1952-53=100`). One (series, unit, market) is one time series.
- `india_wpi` monthly rows exist for 1950-04..1952-03, 1954-04..1956-03 (base 1939) and 1958-04..1960-03 (base
  1952-53); fiscal-year rows cover the gaps; the years 1952-53, 1955-56 and 1956-57 appear in both bases.
- `inr_usd`: 1948 = 3.3085, then `1949-09` = 4.7619 (devaluation of 18 September 1949), and 4.7619 each year to 1960.
- `monthly/economy_m.py`: `WPI_ANCHORS` (a module-level dict label -> value) and `wpi_india(y, m)` = `np.interp` of the
  month index over the sorted anchors, flat beyond the ends. The money engine fills `WPI_ANCHORS` in `init`.

## Files to write

### 1. `sim/params/drivers.yaml` (copy exactly)
```yaml
# Exogenous series the World reads each month (kerala_sim.world.drivers; sim/BUILD-PLAN.md P2-3). Real by default;
# alternate-world changes only through driver_overrides.yaml. A-DR1: approved canon months (to canon_end) keep the
# canon's own anchors. A-DR2: a calendar-year value sits at July and an April-March fiscal-year value at October of its
# first year, unless a monthly value exists at that month; months between points are linear; flat beyond the ends.
# A-DR3: the 1952-53=100 WPI is put on the 1939=100 base by the ratio of the two indices in 1956-57 (the latest year
# with both) and used only where no 1939-based point exists.
canon_end: "1949-12"
files:
  - data/manual/india_macro_1948_1960.csv
  - data/manual/world_prices_1948_1960.csv
wpi_india: {series: india_wpi, unit: "index 1939=100", rebased_unit: "index 1952-53=100", overlap: "1956-57"}
inr_usd: {series: inr_usd, unit: "INR per USD"}          # a step series: the latest value whose period <= the month
prices:                                                    # name -> one (series, unit, market); units as in the CSV
  rubber:      {series: rubber_rss1,  unit: "Straits cents per lb",   market: Singapore}
  tea:         {series: tea_auction,  unit: "Ceylon Rs per lb",       market: Colombo}
  coffee:      {series: coffee,       unit: "US cents per lb",        market: New York}
  pepper:      {series: pepper_black, unit: "Rupees per 112 lb cwt",  market: Cochin}
  coconut_oil: {series: coconut_oil,  unit: "GBP per long ton",       market: London}
  rice_export: {series: rice_export,  unit: "Baht per 60 kg",         market: Bangkok}
# Not exposed yet: copra (no series covers 1950-51 and 1952-60 together), coir_yarn and cashew_kernels (two [?] rows each).
```

### 2. `sim/params/driver_overrides.yaml` (copy exactly)
```yaml
# Alternate-world changes to real drivers (sim/BUILD-PLAN.md P2-3). Empty by default: the real series are used.
# Each override: {id, name, from: "YYYY-MM", to: "YYYY-MM", factor, reason, assumption}; `name` is a key of
# drivers.yaml `prices`, or wpi_india, or inr_usd. The value is multiplied by `factor` for from <= month <= to.
# Every override needs the user's approval of its reason first; each use is logged in the month's drivers.
overrides: []
```

### 3. `sim/kerala_sim/world/drivers.py`
```python
"""World-driver library (sim/BUILD-PLAN.md P2-3): one loader for every exogenous series. Real by default (the CSVs
named in sim/params/drivers.yaml), approved canon anchors to canon_end (A-DR1), gaps by A-DR2, the WPI base change by
A-DR3, alternate-world changes only through sim/params/driver_overrides.yaml (each use logged)."""

def config(path: Path | None = None) -> dict:          # drivers.yaml (default paths.SIM / "params" / "drivers.yaml")
def overrides(path: Path | None = None) -> list[dict]: # driver_overrides.yaml -> its "overrides" list
def table() -> pd.DataFrame:
    """All rows of the configured files, concatenated (paths relative to paths.SIM; read with encoding="utf-8").
    Add a column `kind`: "month" | "year" | "fiscal" (rule in Facts). Cache it (functools.lru_cache)."""
def points(series: str, unit: str, market: str | None = None) -> dict[str, float]:
    """The series' observations as {"YYYY-MM": value}, sorted by label. Rows filtered by series and unit (and market
    when given). Monthly rows at their label; "year" rows at f"{YYYY}-07" and "fiscal" rows at f"{YYYY}-10" (YYYY = the
    first year) **unless a monthly row exists at that label** (A-DR2). Raise ValueError if the filter matches no rows,
    or if two rows land on one label with different values."""
def interp(pts: dict[str, float], label: str) -> float:
    """np.interp over the month index (y * 12 + m - 1) of the sorted labels; flat beyond the ends (same as
    economy_m.wpi_india)."""
def wpi_anchors(cfg: dict | None = None) -> dict[str, float]:
    """The anchors for economy_m.WPI_ANCHORS:
    1. every anchor in sim/params/wpi_anchors.yaml whose label <= canon_end, unchanged (A-DR1);
    2. points(india_wpi, "index 1939=100") with label > canon_end;
    3. points(india_wpi, "index 1952-53=100") with label > canon_end at labels not already in 2, times
       ratio = (1939-based 1956-57 fiscal value) / (1952-53-based 1956-57 fiscal value), read from the rows (A-DR3).
    Return a dict sorted by label."""
def rebase_ratio(cfg: dict | None = None) -> float:     # the A-DR3 ratio used in wpi_anchors (for tests and the log)
def inr_usd(label: str, cfg: dict | None = None) -> float:
    """Step series: the value of the row with the latest period <= label, where a "year" row YYYY counts as
    f"{YYYY}-01"; before the first row, the first row's value."""
def price(name: str, label: str, cfg: dict | None = None, ovr: list | None = None) -> tuple[float, list[str]]:
    """interp(points(...the `prices` entry...), label) times every override for `name` covering label.
    Returns (value, [override ids applied])."""
def month(label: str, cfg: dict | None = None, ovr: list | None = None) -> dict:
    """{"label", "wpi_india": interp(wpi_anchors(), label) x overrides, "inr_usd": inr_usd(label) x overrides,
        "prices": {name: value for every `prices` entry}, "units": {name: unit}, "overrides": [ids applied]}."""
```

### 4. `sim/kerala_sim/world/engines/drivers_m.py`
```python
"""The month's exogenous drivers as World state (P2-3). Runs in every mode (real-world facts are the same in canon and
alternate months); emits no events, draws or indicators, so approved months stay identical. A-DR1..3."""
class Drivers(BaseEngine):
    key = "drivers"
    cadence = frozenset({"M"})
    writes = ("drivers.month",)
    def step(self, world, tick, due, rng) -> Result:
        # d = drivers.month(tick.label); world.put("drivers.month", d, self.key)
        # return Result(assumptions=["A-DR1", "A-DR2", "A-DR3"] + d["overrides"])
    def load_canon(self, world, tick, canon) -> Result:   # same as step (the drivers are real data either way)
```

### 5. `sim/kerala_sim/world/engines/money.py` (these changes only)
- In `init`, replace the block that reads `wpi_anchors.yaml` with `eco.WPI_ANCHORS.update(drivers.wpi_anchors())`
  (`from .. import drivers`). Update the module docstring: anchors now come from the world-driver library.
- In `step`, add `"drivers.month"` to `reads` and add one indicator:
  `"usd_per_krs": round(1.0 / world.get("drivers.month", self.key)["inr_usd"], 5)` (Kerala rupee at par with the
  Indian rupee, as in canon). Nothing else in the file changes.

### 6. Registry and modes
- `sim/params/engines.yaml`: add this line **directly after the `canon` line**:
  `- {key: drivers,     module: kerala_sim.world.engines.drivers_m,   class: Drivers,          enabled: true}`
- `sim/params/world_modes.yaml`: add as the **first** rule, above the 1947-1949 import rule:
  `  - {years: "1947-", engines: [drivers], mode: native}   # real-world drivers in every year (P2-3)`
  Check that `modes.parse_years("1947-")` accepts this form (`"1950-"` is already used); if it does not, BLOCKED.

### 7. `sim/tests/test_world_drivers.py`
Copy the `restore_wpi_anchors` autouse fixture from `tests/test_world_big.py` (tests change `eco.WPI_ANCHORS`).
```python
def test_table_kinds():               # "1952-53" india_wpi rows are "fiscal", "1950-04" "month", "1948" inr_usd "year"
def test_points_unknown_raises():     # points("no_such", "x") -> ValueError
def test_points_rubber():             # rubber Singapore: "1950-08" == 133.77; "1949-07" == 38.19 (1949 annual at July:
                                      # no July 1949 monthly row); no "1950-07" from the 1950 annual (a monthly row is there)
def test_wpi_canon_unchanged():       # {k: v for k, v in wpi_anchors().items() if k <= "1949-12"} == the YAML dict
def test_wpi_real_points():           # "1950-04" 391.3, "1951-04" 457.5, "1952-10" 380.6, "1953-10" 397.5,
                                      # "1956-10" 414.0; no label "1950-10" from a fiscal row (the monthly 1950-10 is
                                      # 411.2); no label > "1949-12" and < "1950-04"
def test_wpi_rebase():                # rebase_ratio() == 414.0 / 105.3; anchors "1957-10" == 108.4 * ratio and
                                      # "1958-04" == 107.4 * ratio (within 1e-9)
def test_wpi_path_1947_1949_identical():  # economy_m.wpi_india(y, m) for every month 1947-01..1949-12 is identical
                                      # (==) with WPI_ANCHORS = the YAML dict and with WPI_ANCHORS = wpi_anchors()
def test_fiscal_means():              # for 1952-53, 1953-54, 1956-57, 1957-58: the mean of interp(wpi_anchors(), m)
                                      # over April..March is within 3% of the fiscal row (1939 base, or the rebased
                                      # 1952-53 row for 1957-58). Print the four deviations; report them.
def test_inr_usd():                   # 1947-08 -> 3.3085, 1949-08 -> 3.3085, 1949-09 -> 4.7619, 1955-06 -> 4.7619
def test_price_and_flat_end():        # price("rubber", "1950-08")[0] == 133.77; price("rubber", "1965-01")[0] == the
                                      # last rubber point; price("tea", "1950-06") lies between its neighbours
def test_override(tmp_path):          # a tmp overrides list [{id: OV-T, name: rubber, from: "1950-06", to: "1950-12",
                                      # factor: 1.5, ...}]: price("rubber", "1950-08", ovr=...) == 1.5 * 133.77 and
                                      # returns ["OV-T"]; "1951-01" unchanged and returns []
def test_month_dict():                # month("1950-08") has the keys listed in the docstring and 6 prices
def test_world_1950_prices():         # runner.make_world(seed=1950, only=["canon", "drivers", "climate", "population",
                                      # "agriculture", "money"]); run 1947-08..1950-12 with CanonSource():
                                      # (a) history indicators for 1947-08..1949-12 equal the canon records' exactly;
                                      # (b) money.month wpi_india in the 1950-04 and 1950-12 history/state equals 391.3
                                      # and 412.6 (find where per-month state is kept: look at runner.step_month and
                                      # World.history; if per-month state is not kept, assert on the 1950-12 state and
                                      # on the indicators column wpi_india_1939_100 instead);
                                      # (c) usd_per_krs == 0.21 in every 1950 month; (d) cpi_yoy for 1950-12 > 0.02
```
`only=` takes engine keys; check `registry.load_engines` for the exact behaviour.

## Done when
- All new tests pass, and the full suite passes (base + 14; report the number you see). `tests/test_world_monthly.py`
  (exact parity 1947-49) and `tests/test_world_big.py` must pass unchanged.
- From `sim`: `..\.venv\Scripts\python.exe -m kerala_sim.world run 1947-08 1950-12 --seed 1950 --tag drv-smoke --no-log`
  completes. In the report paste a table of 1950 months: wpi_india_1939_100, cpi_1939_100, cpi_yoy, govt_approval_pct
  (from the run's indicators.csv). **This run is not canon**; do not write anything about it into `timeline/`, `wiki/`
  or `state/`.
- `git -C C:\Users\anant\kerala-agy\wt\T-0012 diff --stat main` lists only files in Scope (plus the report and this
  task file's status line).

## Checks to run (from `C:\Users\anant\kerala-agy\wt\T-0012\sim`)
- `..\.venv\Scripts\python.exe -m pytest tests\test_world_drivers.py -q -p no:cacheprovider`
- `..\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`
- the smoke run above
- `git -C C:\Users\anant\kerala-agy\wt\T-0012 status --short`

## Context to read first (only these)
- `sim/kerala_sim/monthly/economy_m.py` lines 130-179 (WPI and money)
- `sim/kerala_sim/world/engines/money.py`, `world/modes.py`, `world/registry.py`, `world/runner.py`, `world/README.md`
- `sim/params/wpi_anchors.yaml`, `engines.yaml`, `world_modes.yaml`
- the two CSVs (print the rows of `india_wpi`, `inr_usd` and `rubber_rss1`; do not read the whole files into the report)
- `sim/tests/test_world_big.py` (fixtures, import check)

## Review
Merged 2026-10-22 by Claude. To spec; 13 tests; 195 pass on main with T-0011 and T-0013. The 1947-49 WPI path is unchanged
bit for bit. Fiscal-year means of the gap-filled WPI are within 1.3% of the reported averages. 1950 (not canon): WPI 391 to
413 with the Korean-boom rise from July, CPI inflation 3% to 4-6% a year, approval 37.4 to 36.4. Minor: money.step falls
back to drivers.inr_usd when no drivers engine is loaded (test worlds); harmless. Next part of P2-3: move econ/drivers.py's
pre-1960 world prices (held at 1960 levels today) onto this library, with parity tests.
