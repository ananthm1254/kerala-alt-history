status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude
parallel: runs at the same time as T-0021 and T-0025 (no shared files)

# T-0023: The economic engine reads real world prices from 1950, and the ledger gets revenue entries (B6-3, P2-3 part 2)

## Read this first: how to work on this task
- **Follow this file literally.** Every file, function name, signature, YAML key and test name below is fixed. Do not
  rename, merge or "improve" them. If something is wrong or impossible, stop and write `BLOCKED: <reason>` as the
  first line of your report (AGENTS.md rule 6). Do not design around a problem.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0023`, branch `agy/T-0023`. **Never read, write, `cd`
  into or run anything inside `C:\Users\anant\OneDrive\...`.**
- **Python:** `C:\Users\anant\kerala-agy\wt\T-0023\.venv\Scripts\python.exe`; run tests from
  `C:\Users\anant\kerala-agy\wt\T-0023\sim`. Never `pip install`.
- **Before you start** run the full suite from `sim` (it should say `251 passed`; about two minutes) and write the number.
- **Read-only:** `sim/runs/`, `state/`, `timeline/`, `sim/periods/`, the data CSVs, and every econ file not in Scope.
- **Hard constraints:** (1) the sovereign model's **1948 and 1949 years must not change at all** (the approved ME 1124
  and ME 1125 budgets come from them: `tests/test_policy_ledger.py::test_1949_budget_parity` must pass unchanged);
  (2) **real mode must not change at all** (`tests/test_econ_e1.py` must pass unchanged, and a real-mode run's annual
  table must be identical before and after: add a test).
- Commit on your branch at the end with the message `T-0023: real world prices in E1; ledger revenue entries`.

## Goal
The economic engine E1 (`sim/kerala_sim/econ/`) prices Kerala's plantation and coconut sectors from world prices
(`params/econ_production.yaml` `price_source`, Pink Sheet series names), but before 1960 those prices are held at their
1960 level (`econ/drivers.py` docstring: "Pre-1960 world and India prices are held at their 1960 level"). So E1 cannot
see the Korean-War boom of 1950-51, and its customs revenue misses it. The real 1948-60 series are now in
`sim/data/manual/world_prices_1948_1960.csv` and read by `kerala_sim/world/drivers.py`. This task links them into E1's
sovereign mode **from model year 1950**, and adds an `add_to_revenue` kind to the policy ledger (needed to carry the
1949 devaluation's duty gain into later budgets; the entry itself is added by Claude after the user approves it).

## Facts (check them yourself)
- `econ/prices.py` `traded()`: border price of sector s = sum_c w_c * drv.pw[c] / base.pw[c] * drv.e / base.e, where
  `base` is the calibration year's Drivers (1948 in sovereign mode, from `production.calibrate_benchmark`).
- `econ/pipeline.py` `Model.new`, sovereign branch: `drv_fn(y)` returns `drivers(y, _m.par, ypl, over)`; that is the
  only place sovereign drivers are made each year. Real mode does not use this `drv_fn`.
- Pink Sheet names used (`price_source`): "Rubber, RSS3", "Tea, avg 3 auctions", "Coffee, Arabica", "Coconut oil",
  "Shrimps, Mexican".
- `world/drivers.py`: `points(series, unit, market)`, `interp(pts, label)`, `inr_usd(label)`. LKR per USD is the series
  `lkr_usd` in `india_macro_1948_1960.csv` (a step series like `inr_usd`). GBP: US$ 4.03 to 1949-08, 2.80 from
  1949-09 (`sim/params/fx.yaml` anchors; use `kerala_sim.world.fx.anchor_usd`).

## What to build

### 1. `sim/kerala_sim/econ/world_link.py` (new)
```python
"""Real 1948-60 world prices into E1's sovereign mode (P2-3 part 2). A-DR4: for model years from `from_year` (1950),
each Pink Sheet series c used in price_source gets pw(y) = base.pw[c] x R_c(y), R_c(y) = real_c(y) / real_c(1948), where
real_c is the annual mean (of the 12 monthly interpolated values) of a real US-dollar series from world/drivers.py;
for y >= 1960, pw(y) = pinksheet_c(y) x R_c(1959), so 1960 continues from 1959 (the step at the 1959-60 join is
accepted, weak). A series without real data (Shrimps) keeps R = 1. 1948 and 1949 are never changed."""
SERIES = {
    "Rubber, RSS3":        {"series": "rubber_rss1", "unit": "US cents per lb", "market": "New York", "currency": "USD"},
    "Coffee, Arabica":     {"series": "coffee", "unit": "US cents per lb", "market": "New York", "currency": "USD"},
    "Tea, avg 3 auctions": {"series": "tea_auction", "unit": "Ceylon Rs per lb", "market": "Colombo", "currency": "LKR"},
    "Coconut oil":         {"link": [{"series": "coconut_oil", "unit": "Ceylon Rs per long ton", "market": "Colombo", "currency": "LKR"},
                                     {"series": "coconut_oil", "unit": "GBP per long ton", "market": "London", "currency": "GBP"}]},
}

def usd_month(spec: dict, label: str) -> float:
    """The series' value in US dollars in month label: interp(points(...)) divided by LKR per USD (currency LKR), times
    GBP's US$ value (GBP), or as it is (USD)."""

def annual(name: str, year: int) -> float:
    """Mean of the 12 monthly US-dollar values of SERIES[name] in `year`. For a "link" entry: the first series up to its
    last data month, the second after it, the second scaled by the ratio of the two over the months both have data
    (mean of first / mean of second over the overlap); raise ValueError if they have no overlap."""

def ratio(name: str, year: int) -> float:
    """R_c(year) = annual(name, min(year, 1959)) / annual(name, 1948); 1.0 for names not in SERIES."""

def apply(d, base_pw: dict, year: int, from_year: int = 1950) -> None:
    """In place on a Drivers d: if year < from_year: nothing. Else for each c in d.pw: d.pw[c] = base_pw[c] * ratio(c, year)
    if year <= 1959, else d.pw[c] * ratio(c, 1959). Cache annual() (functools.lru_cache)."""
```

### 2. `econ/pipeline.py` (only the sovereign `drv_fn` and the flag)
In `Model.new`'s sovereign branch, after `d = drivers(y, _m.par, ypl, over)`:
```python
if _m.pp.get("sovereign", {}).get("real_world_prices_from") is not None:
    world_link.apply(d, _base_pw, y, int(_m.pp["sovereign"]["real_world_prices_from"]))
```
with `_base_pw = dict(cal.base.pw)` captured when `drv_fn` is defined (check that `cal.base` is the 1948 Drivers; if
`base.pw` is named differently, use what exists and report it). Add to `sim/params/econ_pipeline.yaml`, under its
`sovereign:` block (create the key if the block exists; if there is no `sovereign:` block, BLOCKED):
`real_world_prices_from: 1950   # A-DR4: real 1948-60 world prices in sovereign mode from this year (P2-3 part 2)`.
(`econ_pipeline.yaml` is in Scope.)

### 3. `econ/ledger.py`: a revenue kind
`KINDS` gains `"add_to_revenue"`: `{id, year, kind: add_to_revenue, head, lakh, title, source}`. In `apply`: `head`
must be a key of `fs.head` (else ValueError); `fs.head[head] = fs.head[head] + lakh / 100`; the debt falls by the same
amount (`delta` for the debt is **negative**: revenue reduces borrowing); notes as for the other kinds with
`delta_lakh = +lakh`. Since revenue heads grow from last year's value, the addition carries forward (A-LG5, add it to
the module docstring: "an added revenue amount carries forward with the head's buoyancy").

### 4. Tests: `sim/tests/test_econ_world_prices.py` (new)
```python
def test_ratio_1948_is_one():            # ratio(c, 1948) == 1.0 for the four names (1e-12)
def test_rubber_boom():                  # ratio("Rubber, RSS3", 1951) > 2.0 (print 1949..1953)
def test_coconut_link():                 # annual("Coconut oil", y) is finite for 1948..1959; print them
def test_shrimps_unchanged():            # ratio("Shrimps, Mexican", 1951) == 1.0
def test_1948_1949_unchanged():          # feeds.run_canon(1949, seed=1949) budget and the 1949 annual row are identical
                                         # with real_world_prices_from = 1950 and with it set to None (monkeypatch the
                                         # loaded params; find where Model.new reads pp)
def test_real_mode_unchanged():          # pipeline.run("real", 1960, 1965, seed=1) annual table identical with the flag on
                                         # and off
def test_1950_customs_higher():          # the 1950 budget's "customs, excise and stamps" is higher with the flag than without
                                         # (print both); and 1951's too
def test_add_to_revenue():               # a tmp ledger with add_to_revenue 100 lakh on "customs, excise and stamps" in 1950:
                                         # the 1950 budget's customs head is 100 higher than without (within 1e-6), the debt
                                         # 1 crore lower, and 1951's customs head still higher than without
def test_add_to_revenue_bad_head():      # an unknown revenue head -> ValueError
```

## Done when
- All new tests pass; the full suite passes (251 + 9 = 260; report the number); `test_policy_ledger.py`,
  `test_econ_e1.py`, `test_world_big.py` pass unchanged. Other tests that assert exact 1950-or-later E1 values may move:
  if one fails only for that reason, report it as BLOCKED with the assertion (do not edit it).
- From `sim`, print and paste into the report: for 1949, 1950, 1951, 1952 the sovereign E1 (`feeds.run_canon(1953,
  seed=1949, ledger=ledger.load())` and the budgets per year: re-run run_canon to each year) revenue total, customs head,
  real growth, CPI, with the flag on and off. Not canon.
- `git -C C:\Users\anant\kerala-agy\wt\T-0023 diff --stat main` lists only Scope files.

## Scope (the only files you may create or change)
- `sim/kerala_sim/econ/world_link.py`
- `sim/kerala_sim/econ/pipeline.py`
- `sim/kerala_sim/econ/ledger.py`
- `sim/params/econ_pipeline.yaml`
- `sim/tests/test_econ_world_prices.py`
- plus the task status line and `collab/reports/T-0023.md`

## Checks to run (from `C:\Users\anant\kerala-agy\wt\T-0023\sim`)
- `..\.venv\Scripts\python.exe -m pytest tests\test_econ_world_prices.py tests\test_policy_ledger.py tests\test_econ_e1.py -q -p no:cacheprovider`
- `..\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`
- `git -C C:\Users\anant\kerala-agy\wt\T-0023 status --short`

## Context to read first (only these)
- `sim/kerala_sim/econ/drivers.py`, `econ/prices.py` (`traded`), `econ/pipeline.py` (`Model.new`), `econ/ledger.py`,
  `econ/production.py` lines 140-215
- `sim/params/econ_production.yaml` lines 25-45, `sim/params/econ_pipeline.yaml`
- `sim/kerala_sim/world/drivers.py`, `world/fx.py`; `sim/tests/test_policy_ledger.py`, `test_econ_e1.py`

## Review
Claude, 2026-10-22: merged (no-ff). Code matches the spec; 1948-49 and real mode identical (tests), 260 pass in the
worktree, 39 targeted tests pass on main. The 1960 join is continuous because base.pw is the 1960 Pink Sheet level held
(base x R(1959) in 1959, pinksheet(1960) x R(1959) in 1960). lkr_usd is a local step lookup, fine. E1's 1950 customs
+138 lakh, 1951 +273; the 1950 kickoff budget re-run and part 2 updated (the hand boom estimate is now a check only).
Gaps for later: pepper, coir and cashew still have no price link (no E1 sector maps to them; T-0024).
