status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude
parallel: runs at the same time as T-0022 and T-0025 (T-0022 also adds a line to engines.yaml and world_modes.yaml:
          that is expected, Claude merges both)

# T-0024: Commodities engine v1: the boom windfall duty and the Commodity Stabilisation Fund (B6-4)

## Read this first: how to work on this task
- **Follow this file literally.** Every file, function name, signature, YAML key, indicator name and test name below is
  fixed. Do not rename, merge or "improve" them. If something is wrong or impossible, stop and write
  `BLOCKED: <reason>` as the first line of your report (AGENTS.md rule 6). Do not design around a problem.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0024`, branch `agy/T-0024`. **Never read, write, `cd`
  into or run anything inside `C:\Users\anant\OneDrive\...`.**
- **Python:** if `C:\Users\anant\kerala-agy\wt\T-0024\.venv\Scripts\python.exe` does not exist, use
  `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe` **only as the interpreter**,
  always with the working directory `C:\Users\anant\kerala-agy\wt\T-0024\sim`. Never `pip install`.
- **Before you start** run the full suite from `sim` (it should say `268 passed`; about two and a half minutes) and write
  the number in the report.
- **Read-only:** `sim/runs/`, `state/`, `timeline/`, `sim/periods/`, the data CSVs, every file not in Scope.
- **Hard constraint:** approved months must not change. 1947-08 to 1949-12 in a World run must equal the canon exactly
  (test 6 checks it), and **no indicator, event or draw may be added before 1950-08**.
- Commit on your branch at the end with the message `T-0024: commodities engine v1 (windfall duty and stabilisation fund)`.

## Goal
The user approved (timeline/1950/_year.md part 2, B2 (b)) a **sliding-scale windfall duty** from 1 August 1950: on
rubber, pepper, coir and tea, half of the export price above its 1949 average is paid into a **Commodity Stabilisation
Fund** at the Reserve Bank of Kerala, and the fund pays out only when the price has been below that average for three
months running. This task builds a small World engine that computes, each month, the price relative to 1949, the duty,
the releases and the fund balance, per commodity. It reports them; it does not feed the budget or the money engine yet
(that is a later task).

## Facts (check them yourself)
- `kerala_sim/world/drivers.py` `price(name, label)` returns `(value, [override ids])` for a name in
  `sim/params/drivers.yaml` `prices` (rubber, tea, coffee, pepper, coconut_oil, rice_export). The Drivers engine puts
  `drivers.month` into the World every month, and `world.get("drivers.month", key)["prices"][name]` is the same value as
  `drivers.price(name, label)[0]`.
- There is **no coir price** in `drivers.yaml` yet, so coir is configured with `price: null` and must be skipped (it
  still appears in `skipped`). Claude adds a coir series later; your code must not special-case the name "coir".
- Engine contract: `kerala_sim/world/contract.py` (`BaseEngine`, `Result`, `Tick`). Copy the style of
  `kerala_sim/world/engines/money.py` for the event dict (keys `date, y, m, day, section, marker, text, importance,
  run_id, engine`) and of `world/engines/society.py` for `save`/`load` (one JSON file in the folder).
- `runner.make_world(seed=...)` and `runner.run(w, start, end, canon_source=CanonSource(), calendar_fn=None)` run the
  World; `w.history[label]["indicators"]` holds each month's indicators (see `tests/test_world_demography.py`).
- The base export values below are E1's 1949 exports by commodity (Rs crore, mean over the draws of
  `feeds.run_canon(1949, seed=1949, ledger=ledger.load())`, `m.ex.exports`), computed by Claude. Use them as given.

## What to build

### 1. `sim/params/commodities.yaml` (new)
```yaml
# Commodities engine v1 (sim/BUILD-PLAN.md B6-4). User decision B2 (b), timeline/1950/_year.md part 2 (approved
# 2026-10-22): from `start`, a windfall duty of `rate` x (price - 1949 average) on each listed commodity's exports, paid
# into the Commodity Stabilisation Fund; released after `release_after` months running below the 1949 average.
# A-M50d (the rule, user). A-CM1: export volumes are held at E1's 1949 level (base_crore, Rs crore a year at 1949
# prices; Claude from feeds.run_canon(1949)), so export value = base x price relative. A-CM2: prices in their market's
# own units (drivers.yaml); only the relative to the 1949 mean is used; the fund earns no interest and is off-budget.
start: "1950-08"
base_year: 1949
rate: 0.5
release_after: 3
commodities:
  rubber: {price: rubber, base_crore: 3.84}
  pepper: {price: pepper, base_crore: 8.70}
  tea:    {price: tea,    base_crore: 12.80}
  coir:   {price: null,   base_crore: 13.75}   # no coir price series yet (drivers.yaml); skipped until one is added
```

### 2. `sim/kerala_sim/world/kits/commodity.py` (new): pure functions, no World
```python
"""Commodities kit v1 (B6-4): the windfall duty and the Commodity Stabilisation Fund. A-M50d, A-CM1, A-CM2 (see
sim/params/commodities.yaml). Amounts in Rs lakh. Pure functions: the engine keeps the state."""
PATH = SIM / "params" / "commodities.yaml"      # from ...paths import SIM

def load(path: Path | None = None) -> dict:
    """The YAML as a dict. ValueError if rate is not in (0, 1], release_after < 1, or a commodity lacks base_crore."""

def base_price(name: str, year: int = 1949) -> float:
    """Mean of drivers.price(name, f"{year}-{m:02d}")[0] for m = 1..12. functools.lru_cache."""

def new_state(cfg: dict) -> dict:
    """{"fund": {c: 0.0}, "below_run": {c: 0}, "released_any": {c: False}} for every commodity in cfg (priced or not)."""

def month_step(cfg: dict, state: dict, label: str, prices: dict) -> tuple[dict, dict]:
    """One month. Returns (new_state, out); never changes `state` in place (copy.deepcopy first).
    If label < cfg["start"]: out = {"label": label, "active": False}; new_state equals state.
    Else, for each commodity c in cfg["commodities"] in YAML order:
      if cfg["commodities"][c]["price"] is None: add c to out["skipped"]; nothing else for c.
      else, with name = cfg["commodities"][c]["price"]:
        rel = prices[name] / base_price(name, cfg["base_year"])
        B = base_crore * 100 / 12                              (Rs lakh a month at 1949 prices)
        export_value = B * rel
        duty = rate * B * max(0.0, rel - 1)
        below_run = state below_run + 1 if rel < 1 else 0
        release = min(fund_before + duty, rate * B * (1 - rel)) if below_run >= release_after else 0.0
        fund = fund_before + duty - release
    out = {"label", "active": True, "rel": {c}, "export_value_lakh": {c}, "duty_lakh": {c}, "release_lakh": {c},
           "fund_lakh": {c}, "duty_total_lakh", "release_total_lakh", "fund_total_lakh", "skipped": [c, ...],
           "first_release": [c for which release > 0 this month and released_any was False]}
    (dicts only over priced commodities; totals are sums over them; new_state["released_any"][c] = True after a
    release)."""
```

### 3. `sim/kerala_sim/world/engines/commodities.py` (new)
```python
class Commodities(BaseEngine):
    key = "commodities"
    cadence = frozenset({"M"})
    reads = ("drivers.month",)
    writes = ("commodities.month",)
```
- `__init__`: `self.cfg = None`, `self.state = None`, `self.history = {}` (label -> out).
- `init(world, tick)`: `self.cfg = commodity.load()`; `self.state = commodity.new_state(self.cfg)`.
- `load_canon(world, tick, canon)`: `world.put("commodities.month", {"label": tick.label, "active": False}, self.key)`;
  return `Result()` (nothing else).
- `handover(world, tick, canon)`: nothing (pass), the state is new from `init`.
- `step(world, tick, due, rng)`: first, if `self.cfg is None`, do what `init` does (as money.py does for `self.fx`);
  then `prices = world.get("drivers.month", self.key)["prices"]`;
  `self.state, out = commodity.month_step(self.cfg, self.state, tick.label, prices)`; `self.history[tick.label] = out`;
  `world.put("commodities.month", out, self.key)`. If not `out["active"]`: return `Result()` (no indicators: the hard
  constraint). Else return a Result with:
  - indicators: `windfall_duty_lakh` = round(duty_total, 2); `fund_release_lakh` = round(release_total, 2);
    `stabilisation_fund_lakh` = round(fund_total, 1); and `export_price_rel_<c>` = round(rel[c], 3) for each priced c.
  - events: in the month `label == cfg["start"]` one event, section `economy`, marker `S`, importance `high`, day 1,
    text exactly: `f"The export windfall duty and the Commodity Stabilisation Fund begin: half of the export price above
    the 1949 average on {names} is paid into the fund at the Reserve Bank of Kerala."` where `names` is the priced
    commodities joined as "rubber, pepper and tea" (commas, " and " before the last); if `skipped` is not empty append
    `f" ({', '.join(skipped)}: no price series yet.)"`. For each c in `first_release`: one event, importance `medium`,
    text `f"The Commodity Stabilisation Fund makes its first payment to {c} growers (Rs {release:.1f} lakh), after three
    months of prices below the 1949 average."`. `date` as in money.py (`f"1 {MN[tick.month]}"`).
  - assumptions: `["A-M50d", "A-CM1", "A-CM2"]`.
- `save(folder)`: write `commodities.json` = `{"state": self.state, "history": self.history}`; `load(folder)` reads it
  back (and sets `self.cfg = commodity.load()` if it is None).

### 4. Registry and modes
- `sim/params/engines.yaml`: add after the `money` line, same column layout:
  `- {key: commodities, module: kerala_sim.world.engines.commodities, class: Commodities, enabled: true}`
- `sim/params/world_modes.yaml`: add `commodities` at the end of the engines list of the `"1947-1949"` **import** rule.

### 5. Tests: `sim/tests/test_world_commodities.py` (new)
```python
def test_base_price_rubber():      # base_price("rubber") == mean of the 12 drivers.price("rubber", "1949-MM")[0] (1e-12); print it
def test_formula_by_hand():        # cfg = load(); prices = {n: 2 * base_price(n) for n in ("rubber","pepper","tea")};
                                   # month_step at "1950-11" from new_state: duty_lakh["rubber"] == 0.5 * 384 / 12 * 1.0
                                   # (= 16.0, 1e-9); export_value_lakh["rubber"] == 64.0; fund == duty; "coir" in skipped
def test_inactive_before_start():  # month_step at "1950-07": out == {"label": "1950-07", "active": False}; state equal
def test_release_rule():           # state with fund["rubber"] = 100.0; three months "1951-06".."1951-08" with rubber at
                                   # 0.8 x base (others at base): release 0, 0, then min(100, 0.5 * 32 * 0.2) = 3.2;
                                   # first_release == ["rubber"] in the third month only; a fourth month at 1.1 x base
                                   # gives below_run 0 and release 0; the input state dict is unchanged (deepcopy)
def test_load_validates(tmp_path): # rate 1.5 -> ValueError; release_after 0 -> ValueError
def test_world_run():              # runner.make_world(seed=1950); run 1947-08..1951-02 (CanonSource, calendar_fn=None):
                                   # 1947-08..1949-12 history equals the canon (events, draws, indicators) as in
                                   # tests/test_world_demography.py::test_import_unchanged; "windfall_duty_lakh" not in
                                   # 1950-07's indicators and present in 1950-08's; exactly one commodities event in
                                   # 1950-08; engine fund total at the end == sum of duty_total - release_total over
                                   # engine.history (1e-6); print label, duty, fund for 1950-08..1951-02
def test_save_load(tmp_path):      # after a few month_steps through the engine (or the run), save, load into a new
                                   # Commodities, state and history equal
```

## Done when
- All 7 new tests pass; the full suite passes (268 + 7 = 275; report the number); `test_world_big.py`,
  `test_world_monthly.py`, `test_world_demography.py` pass unchanged.
- From `sim`, run `..\.venv\Scripts\python.exe -m kerala_sim.world run 1947-08 1951-02 --seed 1950 --tag commod-smoke
  --no-log` (use the interpreter rule above) and paste into the report, for 1950-08 to 1951-02: the three rels, duty,
  release and fund. Not canon.
- `git -C C:\Users\anant\kerala-agy\wt\T-0024 diff --stat main` lists only Scope files.

## Scope (the only files you may create or change)
- `sim/params/commodities.yaml`
- `sim/kerala_sim/world/kits/commodity.py`
- `sim/kerala_sim/world/engines/commodities.py`
- `sim/params/engines.yaml`
- `sim/params/world_modes.yaml`
- `sim/tests/test_world_commodities.py`
- plus the task status line and `collab/reports/T-0024.md`

## Checks to run (from `C:\Users\anant\kerala-agy\wt\T-0024\sim`)
- `..\.venv\Scripts\python.exe -m pytest tests\test_world_commodities.py -q -s -p no:cacheprovider`
- `..\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`
- `git -C C:\Users\anant\kerala-agy\wt\T-0024 status --short`

## Context to read first (only these)
- `sim/kerala_sim/world/contract.py`, `world/drivers.py` (`price`, `month`), `world/engines/drivers_m.py`,
  `world/engines/money.py` (event dict), `world/engines/society.py` (save/load), `world/kits/hazard.py` (kit style)
- `sim/params/drivers.yaml`, `sim/params/engines.yaml`, `sim/params/world_modes.yaml`
- `sim/tests/test_world_demography.py` (World-run test pattern)

## Review
Claude, 2026-10-22: merged (no-ff); 276 pass on main. Code matches the spec. Smoke 1950-08..1951-02: rubber rel
3.2-5.5, pepper 1.55-1.63 (annual series, smooth), tea 1.17 falling to 1.10; duty Rs 65-99 lakh a month, fund Rs 572
lakh by 1951-02. Weak points for later: the 1949 base mixes pre- and post-devaluation months (Sep 1949); pepper and tea
monthly series (T-0025) will sharpen it; coir has no price yet; the fund does not yet feed the money or econ engines.
