status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude
parallel: runs at the same time as T-0018 (both touch `monthly/economy_m.py`, in different functions; Claude merges)

# T-0020: Exchange-rate block: the Kerala rupee's dollar par and the basket rule (P1-10)

## Read this first: how to work on this task
- **Follow this file literally.** Every file, function name, signature, YAML key and test name below is fixed. Do not
  rename, merge or "improve" them. If something is wrong or impossible, stop and write `BLOCKED: <reason>` as the
  first line of your report (AGENTS.md rule 6). Do not design around a problem.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0020`, branch `agy/T-0020`. **Never read, write, `cd`
  into or run anything inside `C:\Users\anant\OneDrive\...`.**
- **Python:** `C:\Users\anant\kerala-agy\wt\T-0020\.venv\Scripts\python.exe`; run tests from
  `C:\Users\anant\kerala-agy\wt\T-0020\sim`. Never `pip install`.
- **Before you start** run the full suite from `sim` (it should say `227 passed`) and write the number in your report.
- **Read-only:** `sim/runs/`, `state/`, `timeline/`, `sim/periods/`, everything in `sim/kerala_sim/` except the files in
  Scope. **The approved months 1947-08..1949-12 must stay identical** (`tests/test_world_big.py`,
  `tests/test_world_monthly.py` pass unchanged).
- **No invented history.** The only real parity changes in `fx.yaml` are the two below, from `research/real/1949.md`.
  Tests that need a later parity change use a tmp copy of `fx.yaml` with an event labelled as a test.
- Commit on your branch at the end with the message `T-0020: exchange-rate block`.

## Goal
The user decided (2026-10-22, `timeline/1950/_year.md` A3, assumption A-MO6) that from the August 1950 changeover the
Kerala rupee has its own par of **21 US cents** (so still Rs 1 = Re 1), with a rule published in the Reserve Bank of
Kerala Act: **when India, Britain or the United States changes its parity, the Reserve Bank of Kerala resets Kerala's par
to hold a trade-weighted basket of the three steady**, using placeholder weights INR 0.5, GBP 0.3, USD 0.2 until trade
shares are measured. Today the money engine assumes a 1:1 Indian-rupee peg forever. This task adds the par, the rule, the
reserves' currency mix and the cross rate, and makes a future Indian devaluation reach Kerala's prices through the rate.
No 1950 number changes: every anchor is fixed in 1950.

## Scope (the only files you may create or change)
- `sim/kerala_sim/world/fx.py` (new)
- `sim/params/fx.yaml` (new; content below, copy exactly)
- `sim/kerala_sim/world/engines/money.py` (step 4 only)
- `sim/kerala_sim/monthly/economy_m.py` (only: the `money_month` keyword in step 3)
- `sim/tests/test_world_fx.py` (new)
- plus the task status line and `collab/reports/T-0020.md`

## Files to write

### 1. `sim/params/fx.yaml` (copy exactly)
```yaml
# The Kerala rupee's exchange-rate regime (user decision 2026-10-22, timeline/1950/_year.md A3; A-MO6..8).
# From par_from the Kerala rupee has a par in US dollars. When an anchor currency's dollar value changes (a parity
# event below), the Reserve Bank of Kerala resets the par by the published basket rule:
#   new par = old par x prod_i (new_usd_i / old_usd_i) ^ w_i      (A-MO6; the dollar's own ratio is 1)
# Only real, sourced parity changes go in `anchors`. Later ones (India 1966, sterling 1967, the dollar 1971) are added
# with sources when the simulation reaches them.
par_from: "1950-08"          # the changeover, when the Indian rupee stops being legal tender (canon). A K7 fact
                             # krs_par_from (effects.facts) moves it
par_usd: 0.21                # US dollars per Kerala rupee at par_from: today's rate (A-MO6)
basket: {INR: 0.5, GBP: 0.3, USD: 0.2}     # placeholder weights (A-MO6, weak) until trade shares are measured
reserve_shift_months: 12     # A-MO7: the RBK moves its reserves from Indian-rupee assets to the basket's mix over 12 months
anchors:                     # US dollars per unit of each anchor currency, by month of effect
  INR:
    - {from: "1947-08", usd: 0.30225, source: "research/real/1949.md (par before the devaluation)"}
    - {from: "1949-09", usd: 0.2100, source: "research/real/1949.md (devaluation of 19 September 1949)"}
  GBP:
    - {from: "1947-08", usd: 4.03, source: "research/real/1949.md"}
    - {from: "1949-09", usd: 2.80, source: "research/real/1949.md (devaluation of 18 September 1949)"}
  USD:
    - {from: "1947-08", usd: 1.0, source: "numeraire"}
```

### 2. `sim/kerala_sim/world/fx.py`
```python
"""Exchange-rate block (sim/BUILD-PLAN.md P1-10). A-MO6: dollar par from par_from with the published basket rule.
A-MO7: reserves move from Indian-rupee assets to the basket's currency mix over reserve_shift_months. A-MO8: the RBK's
gain or loss on revaluing its reserves at a parity event is reported, not fed back into the note cover."""
PATH = paths.SIM / "params" / "fx.yaml"

def load(path: Path | None = None) -> dict:
    """Read and validate (utf-8): basket weights sum to 1 (1e-9), every basket currency has anchors, anchors sorted by
    `from`, usd > 0. ValueError otherwise."""

def anchor_usd(cfg: dict, cur: str, label: str) -> float:
    """US dollars per unit of `cur` in month `label`: the latest anchor entry with from <= label (the first if none)."""

def events(cfg: dict, start: str, end: str) -> list[str]:
    """Sorted labels in (start, end] at which any basket currency's anchor changes."""

def basket_reset(par_usd: float, old: dict, new: dict, weights: dict) -> float:
    """par_usd x prod_i (new[i] / old[i]) ** weights[i]. old/new: {cur: usd per unit}."""

def par_start(cfg: dict, facts: dict | None = None) -> str:
    """facts["krs_par_from"] if present (a K7 effect), else cfg["par_from"]."""

def reserve_shares(cfg: dict, label: str, start: str) -> dict:
    """{cur: share}: all INR before `start`; then linear from {INR: 1} to cfg["basket"] over reserve_shift_months
    (the share at month k after start is k / n of the way, k = 1..n; the basket from month n on)."""

def valuation(reserves: float, shares: dict, old: dict, new: dict, par_old: float, par_new: float) -> float:
    """Kerala-rupee gain (+) or loss (-) on revaluing reserves at a parity event:
    reserves x sum_i shares[i] x ((new[i] / par_new) / (old[i] / par_old) - 1)."""
```

### 3. `sim/kerala_sim/monthly/economy_m.py`
`money_month(ms, y, m, premium, inr_per_krs: float = 1.0)`: India's WPI enters Kerala's prices in Kerala rupees, so use
`w = wpi_india(y, m) / inr_per_krs` in place of `w = wpi_india(y, m)` (the default keeps every canon number identical).
Mention it in the docstring (A-MO6). Nothing else changes.

### 4. `sim/kerala_sim/world/engines/money.py`
- New state: `self.fx = None` (the loaded cfg), `self.par_usd: float | None = None` (None before the par starts),
  `self.par_label: str | None = None`, `self.resets: list[dict] = []`. Save/load them in `ms.json` (keep old keys).
- `reads` gains `"effects.facts"` (read with try/except KeyError -> {}; T-0018 adds that engine in parallel).
- In `step`, before calling `eco.money_month`:
  ```python
  start = fx.par_start(self.fx, facts)
  if self.par_usd is None and tick.label >= start:
      self.par_usd, self.par_label = float(self.fx["par_usd"]), tick.label          # the par is declared
  if self.par_usd is not None:
      prev = prev_label(tick.label)
      if tick.label in fx.events(self.fx, prev, tick.label):                         # a parity event this month
          old = {c: fx.anchor_usd(self.fx, c, prev) for c in self.fx["basket"]}
          new = {c: fx.anchor_usd(self.fx, c, tick.label) for c in self.fx["basket"]}
          par_new = fx.basket_reset(self.par_usd, old, new, self.fx["basket"])
          shares = fx.reserve_shares(self.fx, prev, self.par_label)
          val = fx.valuation(<reserves from the last month's money dict, rbk_reserves_crore>, shares, old, new,
                             self.par_usd, par_new)
          self.resets.append({"label": tick.label, "old_par": self.par_usd, "new_par": par_new, "valuation_crore": val})
          events.append(<an event: section "economy", marker "S", importance "high", text: "Under the Reserve Bank of
                         Kerala Act's basket rule the Kerala rupee's par moves from X to Y US cents (India / Britain /
                         the US changed parity)."; same keys as the hazards engine's events>)
          self.par_usd = par_new
      inr_per_krs = self.par_usd / fx.anchor_usd(self.fx, "INR", tick.label)
  else:
      inr_per_krs = 1.0
  mo = eco.money_month(self.ms, tick.year, tick.month, food["open_market_premium"], inr_per_krs=inr_per_krs)
  ```
- Indicators: before the par, unchanged (including `usd_per_krs` from the drivers, as now). From the par:
  `usd_per_krs` = round(par, 5) (replacing the drivers-based value), `inr_per_krs` = round(inr_per_krs, 4),
  `krs_par_usd_cents` = round(100 * par, 3), and the reserve shares `rbk_reserves_inr_share`, `_gbp_share`,
  `_usd_share` (round 3), and `rbk_fx_valuation_crore` (0.0 except in an event month). Add `"A-MO6", "A-MO7",
  "A-MO8"` to the Result's assumptions. Return `events` in the Result.
- `init`: `self.fx = fx.load()`. Nothing else changes; `load_canon` and `handover` stay as they are (handover: the par
  is None, since canon months are before August 1950).

### 5. Tests: `sim/tests/test_world_fx.py`
Copy the `restore_wpi_anchors` autouse fixture from `tests/test_world_big.py`.
```python
def test_load_and_validate(tmp_path):  # the real file loads; weights summing to 0.9 -> ValueError
def test_anchor_usd():                 # INR 1949-08 -> 0.30225, 1949-09 -> 0.21; GBP 1950-01 -> 2.80
def test_basket_reset_math():          # old INR 0.21 -> new 0.21*0.635 (others unchanged): new par == 0.21 * 0.635**0.5
                                       # (1e-12); all ratios 1 -> par unchanged
def test_reserve_shares():             # start "1950-08", n 12: 1950-07 all INR; 1950-08 1/12 of the way; 1951-07 the basket
def test_par_start_fact():             # par_start(cfg, {"krs_par_from": "1951-08"}) == "1951-08"; without facts "1950-08"
def test_money_month_default():        # money_month with inr_per_krs=1.0 equals the call without it (same MoneyState copy)
def test_world_1950(run):              # full World seed 1950, 1947-08..1950-12: 1947-08..1949-12 history equals canon; from
                                       # 1950-08 krs_par_usd_cents == 21.0, inr_per_krs == 1.0, usd_per_krs == 0.21,
                                       # INR share falls each month from 1950-08; before 1950-08 none of the new columns
def test_basket_rule_event(tmp_path, monkeypatch):  # a tmp fx.yaml = the real one plus a TEST anchor INR
                                       # {from: "1950-10", usd: 0.13335, source: "TEST ONLY: not a real event"} (money's
                                       # config path must be injectable: add `Money.FX_PATH = None` used by init): run to
                                       # 1950-12: in 1950-10 krs_par_usd_cents == round(100 * 0.21 * (0.13335/0.21)**0.5, 3),
                                       # inr_per_krs > 1.2, one parity event in 1950-10's events, and cpi_1939_100 in 1950-12
                                       # is lower than in the run without the TEST anchor (Indian prices are cheaper in
                                       # Kerala rupees)
def test_save_load(tmp_path):          # par_usd, par_label and resets survive save/load
```

## Done when
- All new tests pass; the full suite passes (227 + 9 = 236; report the number); `test_world_big.py`,
  `test_world_monthly.py`, `test_world_drivers.py` pass unchanged.
- `..\.venv\Scripts\python.exe -m kerala_sim.world run 1947-08 1950-12 --seed 1950 --tag fx-smoke --no-log` completes; paste
  the 1950-07..1950-12 rows of usd_per_krs, inr_per_krs, krs_par_usd_cents and the reserve shares. Not canon: write
  nothing into `timeline/`, `wiki/`, `state/`.
- `git -C C:\Users\anant\kerala-agy\wt\T-0020 diff --stat main` lists only Scope files.

## Checks to run (from `C:\Users\anant\kerala-agy\wt\T-0020\sim`)
- `..\.venv\Scripts\python.exe -m pytest tests\test_world_fx.py -q -p no:cacheprovider`
- `..\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`
- the smoke run; `git -C C:\Users\anant\kerala-agy\wt\T-0020 status --short`

## Context to read first (only these)
- `sim/kerala_sim/world/engines/money.py`, `world/drivers.py`, `world/engines/hazards.py` (event shape)
- `sim/kerala_sim/monthly/economy_m.py` lines 137-180
- `research/real/1949.md` lines 460-475 (the parities); `timeline/1950/_year.md` section A3
- `sim/tests/test_world_drivers.py`, `test_world_big.py`

## Review
Merged 2026-10-22 by Claude. To spec; 9 tests; 236 pass on main. 1950 (not canon): par 21 US cents from 1950-08, inr_per_krs 1.0,
and the reserves' INR share falls by 1/24 a month towards the basket. The test-only Indian devaluation resets the par by
the rule and lowers Kerala's CPI. Note: after a parity change the indicator wpi_india_1939_100 is India's WPI in Kerala
rupees (money_month returns the scaled value). Rename or split it when the first real parity change comes (1966).
