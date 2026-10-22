status: done
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude
parallel: runs at the same time as T-0026 and T-0027 (research only; no shared files)

# T-0028: Development Fund kit v1: the fund split, the moving base, capital projects, private credit, power

## Read this first: how to work on this task
- **Follow this file literally.** Every file, function name, signature, YAML key, dict key and test name below is fixed.
  Do not rename, merge or "improve" them. If something is wrong or impossible, stop and write `BLOCKED: <reason>` as
  the first line of your report. Do not design around a problem.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0028`, branch `agy/T-0028`. **Never read, write, `cd`
  into or run anything inside `C:\Users\anant\OneDrive\...`.**
- **Python:** if `C:\Users\anant\kerala-agy\wt\T-0028\.venv\Scripts\python.exe` does not exist, use
  `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe` **only as the interpreter**,
  always with the working directory `C:\Users\anant\kerala-agy\wt\T-0028\sim`. Never `pip install`.
- **Before you start** run the full suite from `sim` (`python -m pytest -q`; it should say `285 passed`; about three
  minutes) and write the number in the report.
- **This task builds pure functions and YAML only.** No new World engine and no change to any engine file. The engine
  that uses this kit is the next task (T-0029).
- **Read-only:** `sim/runs/`, `state/`, `timeline/`, `sim/periods/`, the data CSVs, every file not in Scope.
- **Hard constraint:** the existing commodities numbers before **1951-08** must not change. Test 9 checks that
  `month_step` gives exactly the old values for every month 1950-08 to 1951-07 on the real prices.
- **Never invent numbers.** Where this file says `null`, write `null`. Claude fills those values after research.
- Commit on your branch at the end with the message
  `T-0028: development fund kit v1 (split, moving base, projects, private credit, power)`.

## Scope (the only files you may create or change)
- `sim/params/commodities.yaml` (add three keys, section 1)
- `sim/kerala_sim/world/kits/commodity.py` (change `month_step` and `load`, add `moving_base`, section 2)
- `sim/params/development.yaml` (new, section 3)
- `sim/params/projects.yaml` (new, section 4)
- `sim/kerala_sim/world/kits/development.py` (new, section 5)
- `sim/tests/test_development_kit.py` (new, section 6)
- `sim/tests/fixtures/development_test.yaml` and `sim/tests/fixtures/projects_test.yaml` (new, section 6; create the
  `fixtures` folder if it does not exist)
- the task status line (set it to `done`) and `collab/reports/T-0028.md`

## Goal (what the user approved: timeline/1951/_year.md part 1, 2026-10-22)
- **B1:** from 1 August 1951 a Kerala Development Fund Act splits the Commodity Stabilisation Fund. 30% stays as the
  price-support **reserve** (inside the existing commodities fund). 70% goes to development accounts: **education and
  health** 30 points, **industry joint ventures** 30 points and a **private credit line** 10 points. The 40% for
  industry is split 75/25 between the joint ventures and the private line. On the day of the split the existing
  balance is divided the same way, and every later month's duty is too.
- **B2 (c):** from August 1952 the duty and the release rule are measured against a **moving base**: the mean price of
  the 36 months before the current month, instead of the 1949 average.
- **B3 (a):** the reserve earns interest (the rate is `0.0` until research gives it).
- **B4 (a):** a project's running cost goes into the ordinary budget when it opens. New running costs in total may not
  exceed one-third of the growth in ordinary revenue since 1951; a finished project waits until there is room.
- **C1, D1, D2:** a list of projects is funded in a fixed priority order, each with a cost, a build time (with a chance
  of delay and overrun), a share paid by the fund (the rest by a foreign partner or a loan), and outputs once open.
  Industrial plants need electric power, and hydro schemes supply it.

## Facts (check them yourself)
- `kerala_sim/world/kits/commodity.py` today: `load`, `base_price(name, year)`, `new_state`, `month_step`. Read it
  fully first. `kerala_sim/world/drivers.py` `price(name, label)` returns `(value, [override ids])`.
- The real price series run to 1960 (`sim/data/manual/world_prices_1948_1960.csv` through `drivers.price`), so
  `drivers.price("rubber", "1949-08")` and later labels work.
- Labels are `"YYYY-MM"` strings and compare correctly as strings.
- `numpy.random.Generator` (`rng.lognormal(mean, sigma)`) is the random generator the World passes to engines.

## What to build

### 1. `sim/params/commodities.yaml`: add these keys at the end (keep everything that is there)
```yaml
# 1951 (timeline/1951/_year.md part 1, approved 2026-10-22). B1: from split.from the fund keeps reserve_share of the
# balance and of each month's duty; the rest is transferred to the Development Fund (kits/development.py). B2 (c): from
# moving_base_from the base price is the mean of the 36 months before the month (A-51f). B3: the reserve earns
# reserve_interest_pa from split.from (0.0 until the rate is researched).
split: {from: "1951-08", reserve_share: 0.30}
moving_base_from: "1952-08"
moving_base_months: 36
reserve_interest_pa: 0.0
```

### 2. `sim/kerala_sim/world/kits/commodity.py`: changes
- `load(path)`: also validate. `split.reserve_share` must be in [0, 1] (`ValueError` otherwise). `moving_base_months`
  must be >= 1. `reserve_interest_pa` must be >= 0. **If a key is missing, treat it as absent** (no split, no moving
  base, interest 0), so old YAML files still load.
- New function:
```python
@functools.lru_cache(maxsize=None)
def moving_base(name: str, label: str, months: int) -> float:
    """Mean of drivers.price(name, L)[0] over the `months` labels before `label` (L = label minus 1 month, minus 2
    months, ... minus `months` months; `label` itself is not included). Use the helper _minus_months below."""

def _minus_months(label: str, k: int) -> str:
    """'1952-08', 1 -> '1952-07'; '1952-01', 1 -> '1951-12'; '1952-08', 36 -> '1949-08'."""
```
- `month_step(cfg, state, label, prices)`: keep everything it does now, with these changes **in this order** for each
  priced commodity c:
  1. **base:** `base_p = moving_base(name, label, cfg["moving_base_months"])` if `"moving_base_from"` is in cfg and
     `label >= cfg["moving_base_from"]`; otherwise `base_price(name, cfg["base_year"])` as now.
     `rel = prices[name] / base_p`.
  2. `B`, `export_value`, `duty`, `below_run` and `release` are computed as now (with this `rel`).
  3. **split:** let `split = cfg.get("split")`. If `split` and `label >= split["from"]`:
     - `rs = split["reserve_share"]`;
     - `one_off = (1 - rs) * fund_before` if `label == split["from"]`, else `0.0` (the existing balance, split once);
     - `transfer = one_off + (1 - rs) * duty`;
     - `fund = fund_before - one_off + rs * duty - release`.
     Otherwise `transfer = 0.0` and `fund = fund_before + duty - release` (as now).
     **The release is computed from `fund_before + duty` exactly as now, before this step**, and it is capped so that
     `fund` is never negative: if the formula above gives `fund < 0`, set `release = release + fund` and then
     `fund = 0.0`.
  4. **interest:** if `split` and `label >= split["from"]`: `interest = fund * cfg.get("reserve_interest_pa", 0.0) / 12`
     and `fund = fund + interest`; otherwise `interest = 0.0`.
- `out` gains three dicts and three totals (only over priced commodities): `"transfer_lakh": {c}`,
  `"interest_lakh": {c}`, `"base_price": {c}` (the `base_p` used), and `"transfer_total_lakh"`,
  `"interest_total_lakh"`, plus `"base_kind"`: `"moving"` or `"1949"`. Every key that `out` has today stays, with the
  same meaning. (`fund_lakh` is now the reserve after the split.)
- The inactive branch (`label < cfg["start"]`) is unchanged.

### 3. `sim/params/development.yaml` (new): copy exactly
```yaml
# Development Fund v1 (timeline/1951/_year.md part 1, approved by the user 2026-10-22: B1, B3, B4, C1, D1, D2).
# Amounts in Rs lakh. `null` = not yet researched (T-0027); the kit then skips that piece and says so in `out["skipped"]`.
act_from: "1951-08"                     # B1 (a): the Kerala Development Fund Act, with the ME 1127 budget
# Shares of the gross fund (the reserve's 0.30 stays in commodities.yaml split.reserve_share). The transfer from the
# commodities kit is divided in proportion: 0.30 : 0.30 : 0.10. A-51d: the industry 0.40 is split 75/25.
accounts: {edu_health: 0.30, industry_jv: 0.30, private_credit: 0.10}
running_cost_cap:                       # B4 (a), A-51c (Claude, weak)
  share_of_revenue_growth: 0.3333
  revenue_base_year: 1951               # ordinary revenue of the 1951 budget is the base
power:                                  # D1: industry needs power; hydro supplies it
  base_mw: 38.5                         # canon: Pallivasal I and II (state/world-state.md, 1947)
  base_load_mw_1951: null               # load already on the grid in 1951 (research)
  base_load_growth_pa: null             # yearly growth of that load (research)
private_credit:                         # D2 (a): Industrial Bank credit line for local private firms
  lend_max_lakh_pa: null                # how fast the line can be lent out (research or Claude, weak)
  loan_years: null
  interest_pa: null
  default_pa: null
  output_per_lakh_capital: null         # yearly output (Rs lakh) per Rs lakh of capital
  jobs_per_lakh_capital: null
risk:                                   # delay and overrun draws by kind (lognormal multipliers; research)
  default: {delay_median: null, delay_sigma: null, overrun_median: null, overrun_sigma: null}
loan_wait_max_months: 24                # D1: a project waiting for a loan this long is paid by the fund instead
```

### 4. `sim/params/projects.yaml` (new): copy exactly
The order is the funding priority (C1: 1, 6, 3, 2, 5, 4, 7; D1: 1–3 now, 4–5 from 1953). Every number is `null`
until T-0027. Claude fills them.
```yaml
# Capital projects v1 (timeline/1951/_year.md part 1, approved 2026-10-22: C1 and D1). Order = funding priority within
# each account. Units: Rs lakh; months; MW. `null` = to be filled from research (T-0027); a project with cost_lakh null
# is skipped ("unpriced"). kinds: hydro, fertiliser, minerals, chemicals, shipyard, medical_college, polytechnic,
# health_centre, college, school, scholarship. A `programme: true` project has no build: it spends annual_lakh a year
# from `start` while the account allows, and has no outputs other than its running cost (A-51g).
projects:
  # education and health (C1)
  - {id: tvm_medical_college, name: "Trivandrum Medical College", account: edu_health, kind: medical_college, start: "1951-08", cost_lakh: null, build_months: null, fund_share: 1.0, running_cost_lakh: null, cdr_cut_per_1000: null}
  - {id: polytechnic_alwaye, name: "Alwaye Polytechnic", account: edu_health, kind: polytechnic, start: "1951-08", cost_lakh: null, build_months: null, fund_share: 1.0, running_cost_lakh: null}
  - {id: polytechnic_quilon, name: "Quilon Polytechnic", account: edu_health, kind: polytechnic, start: "1951-08", cost_lakh: null, build_months: null, fund_share: 1.0, running_cost_lakh: null}
  - {id: polytechnic_calicut, name: "Calicut Polytechnic", account: edu_health, kind: polytechnic, start: "1951-08", cost_lakh: null, build_months: null, fund_share: 1.0, running_cost_lakh: null}
  - {id: rhc_batch_1, name: "Rural health centres, first batch", account: edu_health, kind: health_centre, start: "1951-10", cost_lakh: null, build_months: null, fund_share: 1.0, running_cost_lakh: null, cdr_cut_per_1000: null}
  - {id: rhc_batch_2, name: "Rural health centres, second batch", account: edu_health, kind: health_centre, start: "1952-10", cost_lakh: null, build_months: null, fund_share: 1.0, running_cost_lakh: null, cdr_cut_per_1000: null}
  - {id: rhc_batch_3, name: "Rural health centres, third batch", account: edu_health, kind: health_centre, start: "1953-10", cost_lakh: null, build_months: null, fund_share: 1.0, running_cost_lakh: null, cdr_cut_per_1000: null}
  - {id: calicut_medical_college, name: "Calicut Medical College", account: edu_health, kind: medical_college, start: "1952-08", cost_lakh: null, build_months: null, fund_share: 1.0, running_cost_lakh: null, cdr_cut_per_1000: null}
  - {id: teacher_training, name: "Teacher training colleges", account: edu_health, kind: college, start: "1952-01", cost_lakh: null, build_months: null, fund_share: 1.0, running_cost_lakh: null}
  - {id: school_buildings, name: "School buildings programme", account: edu_health, kind: school, start: "1952-01", programme: true, annual_lakh: null, running_cost_lakh: null}
  - {id: scholarships_abroad, name: "Scholarships abroad", account: edu_health, kind: scholarship, start: "1951-08", programme: true, annual_lakh: null, running_cost_lakh: null}
  # industry joint ventures (D1, D2): fund_share is the fund's equity; the partner and the loan pay the rest
  - {id: hydro_sengulam, name: "Sengulam hydro-electric scheme", account: industry_jv, kind: hydro, start: "1951-08", cost_lakh: null, build_months: null, fund_share: null, loan_fact: {name: world_bank_power, ok: ["approved within the year"], refused: ["refused"]}, power_mw: null, running_cost_lakh: null, jobs: null}
  - {id: fact_expansion, name: "FACT expansion, Alwaye", account: industry_jv, kind: fertiliser, start: "1951-08", cost_lakh: null, build_months: null, fund_share: null, power_need_mw: null, output_value: null, output_unit: "t/yr ammonium sulphate", running_cost_lakh: 0.0, jobs: null}
  - {id: alwaye_rare_earths, name: "Alwaye rare-earths and thorium plant", account: industry_jv, kind: minerals, start: "1951-11", cost_lakh: null, build_months: null, fund_share: null, power_need_mw: null, output_value: null, output_unit: "t/yr monazite processed", running_cost_lakh: 0.0, jobs: null}
  - {id: titanium_expansion, name: "Kerala Titanium pigment expansion", account: industry_jv, kind: chemicals, start: "1953-01", cost_lakh: null, build_months: null, fund_share: null, power_need_mw: null, output_value: null, output_unit: "t/yr titanium dioxide", running_cost_lakh: 0.0, jobs: null}
  - {id: cochin_dry_dock, name: "Cochin ship-repair dry dock", account: industry_jv, kind: shipyard, start: "1953-01", cost_lakh: null, build_months: null, fund_share: null, power_need_mw: null, output_value: null, output_unit: "ships repaired a year", running_cost_lakh: 0.0, jobs: null}
```

### 5. `sim/kerala_sim/world/kits/development.py` (new): pure functions, no World
Module docstring: `"""Development Fund kit v1 (timeline/1951/_year.md part 1: B1, B3, B4, C1, D1, D2). Amounts in Rs
lakh. Pure functions; the engine (T-0029) keeps the state. A-51c, A-51d, A-51g; null parameters are skipped and
listed in out["skipped"]."""`

```python
from __future__ import annotations
import copy
from pathlib import Path
import yaml
from ...paths import SIM

PATH = SIM / "params" / "development.yaml"
PROJECTS_PATH = SIM / "params" / "projects.yaml"
ACCOUNTS = ("edu_health", "industry_jv", "private_credit")
HEALTH_KINDS = ("medical_college", "health_centre")
EDUCATION_KINDS = ("polytechnic", "college", "school", "scholarship")
INDUSTRY_KINDS = ("fertiliser", "minerals", "chemicals", "shipyard")

def load(path: Path | None = None, projects_path: Path | None = None) -> dict:
    """Read both YAML files (utf-8). Return the development dict with an added key "projects" = the list from
    projects.yaml. ValueError if: the three account keys are not exactly ACCOUNTS; an account share is negative; a
    project id repeats; a project's account is not in ("edu_health", "industry_jv"); a project's kind is not in
    HEALTH_KINDS + EDUCATION_KINDS + INDUSTRY_KINDS + ("hydro",); a non-programme project's fund_share is not null
    and not in (0, 1]."""

def new_state(cfg: dict) -> dict:
    """{"accounts": {a: 0.0 for a in ACCOUNTS},
        "projects": {p["id"]: {"status": "planned", "start_label": None, "months_total": None, "months_done": 0,
                               "cost_actual": None, "fund_need": None, "fund_paid": 0.0, "stalled_months": 0,
                               "wait_loan_months": 0, "wait_budget_months": 0, "opened_label": None,
                               "fund_covers_loan": False} for p in cfg["projects"]},
        "private": {"outstanding": 0.0, "capital": 0.0, "lent_total": 0.0, "defaults_total": 0.0},
        "running_total_lakh": 0.0}"""

def risk_for(cfg: dict, kind: str) -> dict:
    """cfg["risk"][kind] if present, else cfg["risk"]["default"]."""

def draw_build(cfg: dict, project: dict, rng) -> tuple[int, float]:
    """(months_total, cost_actual) for a project that starts now. r = risk_for(cfg, project["kind"]).
    If any of r's four values is None: return (int(project["build_months"]), float(project["cost_lakh"])) and draw
    nothing. Else, in this order, delay = rng.lognormal(math.log(r["delay_median"]), r["delay_sigma"]) and
    overrun = rng.lognormal(math.log(r["overrun_median"]), r["overrun_sigma"]);
    return (max(1, round(project["build_months"] * delay)), project["cost_lakh"] * overrun)."""

def power_balance(cfg: dict, state: dict, label: str) -> dict:
    """{"supply_mw", "base_load_mw", "available_mw", "need_mw", "factor", "skipped"}.
    supply = cfg["power"]["base_mw"] + sum of power_mw over projects with status "open" and kind "hydro".
    If base_load_mw_1951 or base_load_growth_pa is None: base_load = 0.0 and "skipped" = ["power.base_load"]
    (month_step adds it to its own skipped list and leaves the "skipped" key out of out["power"]); else "skipped" = [].
    Else base_load = base_load_mw_1951 * (1 + growth) ** (year - 1951),
    with year = int(label[:4]).
    available = max(0.0, supply - base_load); need = sum of power_need_mw (None counts as 0) over open projects of the
    INDUSTRY_KINDS; factor = 1.0 if need == 0 else min(1.0, available / need)."""

def month_step(cfg: dict, state: dict, label: str, transfer_lakh: float, facts: dict, revenue_now: float | None,
               revenue_base: float | None, rng) -> tuple[dict, dict]:
    """One month. Never changes `state` in place (copy.deepcopy first). Returns (new_state, out)."""
```

**Optional project keys** (`cdr_cut_per_1000`, `power_mw`, `power_need_mw`, `output_value`, `jobs`, `loan_fact`,
`programme`, `annual_lakh`, `running_cost_lakh`) are read with `p.get(key)`. A missing key means None.

**`month_step` does these steps in this exact order:**
1. If `label < cfg["act_from"]`: return `(copy of state, {"label": label, "active": False})`.
2. **Credit the transfer:** `total = sum(cfg["accounts"].values())`; for each account a,
   `accounts[a] += transfer_lakh * cfg["accounts"][a] / total`. Record `credited = {a: amount}`.
3. **Private credit line** (account `private_credit`). Let `pc = cfg["private_credit"]`. If any of `lend_max_lakh_pa`,
   `loan_years`, `interest_pa`, `default_pa` is None, add `"private_credit"` to skipped and do nothing in this step.
   Otherwise:
   - `defaults = outstanding * default_pa / 12`; `outstanding -= defaults`;
   - `repay = outstanding / (loan_years * 12)`; `interest = outstanding * interest_pa / 12`;
     `outstanding -= repay`; `accounts["private_credit"] += repay + interest`;
   - `lend = min(accounts["private_credit"], lend_max_lakh_pa / 12)`; `accounts["private_credit"] -= lend`;
     `outstanding += lend`; `capital += lend - defaults`; `lent_total += lend`; `defaults_total += defaults`.
   - `private_output_lakh_pa = capital * output_per_lakh_capital` (0.0 and "private_credit.output" in skipped if that
     parameter is None); `private_jobs = capital * jobs_per_lakh_capital` (0.0 and "private_credit.jobs" in skipped
     if None).
4. **Start projects.** For each project p **in YAML order** with status `"planned"` and `label >= p["start"]`:
   - if `p["cost_lakh"]` is None (or, for a programme, `p["annual_lakh"]` is None): add `f"project.{id}"` to skipped,
     leave it planned, and go on;
   - if `p.get("programme")`: set status `"running"`, `start_label = label`, and go on (programmes have no build);
   - if `p["build_months"]` is None or (`p["fund_share"]` is None and the kind is not a programme): add
     `f"project.{id}"` to skipped and go on;
   - **loan check:** if `p.get("loan_fact")`: `v = facts.get(p["loan_fact"]["name"])`. If `v in loan_fact["refused"]`
     or `wait_loan_months >= cfg["loan_wait_max_months"]`: set `fund_covers_loan = True` (the fund pays the loan's
     part; event "finance"). Elif `v not in loan_fact["ok"]`: `wait_loan_months += 1`, leave it planned, and go on
     (event "waiting for the loan" only in the first month it waits).
   - start: `months_total, cost_actual = draw_build(cfg, p, rng)`. `share = 1.0 if fund_covers_loan else
     p["fund_share"]`. `fund_need = cost_actual * share`. Status `"building"`, `start_label = label`. Event "start".
5. **Pay for building projects and programmes**, in YAML order:
   - building: `due = fund_need / months_total`. If `accounts[p["account"]] >= due`: pay it, `fund_paid += due`,
     `months_done += 1`. Else: pay nothing, `stalled_months += 1` (event "stalled" in the first stalled month of a
     run of stalls only). When `months_done >= months_total`: status `"complete"` (event "complete").
   - running programme: `due = p["annual_lakh"] / 12`; pay `min(due, account)` and add it to `fund_paid`.
6. **Open completed projects** (status `"complete"`), in YAML order. `rc = p["running_cost_lakh"] or 0.0`.
   If `revenue_now` or `revenue_base` is None, `room = inf` and add `"running_cost_cap"` to skipped. Else
   `room = cfg["running_cost_cap"]["share_of_revenue_growth"] * max(0.0, revenue_now - revenue_base) -
   running_total_lakh`. If `rc <= room`: status `"open"`, `opened_label = label`, `running_total_lakh += rc` (event
   "open"). Else `wait_budget_months += 1` (event "waiting for budget room" only in its first waiting month).
   Running programmes add their `running_cost_lakh` (if not None) to `running_total_lakh` once, in the month they
   start (no cap check: they are small and approved as programmes).
7. **Outputs:** `pw = power_balance(cfg, new_state, label)`. For each open industrial project:
   `output = (p["output_value"] or 0.0) * pw["factor"]`. `cdr_cut = sum of cdr_cut_per_1000` (None counts as 0) over
   open projects of HEALTH_KINDS. `education_running_lakh = sum of running_cost_lakh` over open or running projects
   of EDUCATION_KINDS. `jobs = sum of jobs` (None counts as 0) over open industrial and hydro projects.

**`out` keys (all always present when active):**
`label, active (True), credited {a}, accounts {a} (after the month), private {outstanding, capital, lent, repaid,
defaults, interest, output_lakh_pa, jobs}, projects {id: status}, events [dicts], power {the power_balance dict},
industry_output {id: output}, jobs, cdr_cut_per_1000, education_running_lakh, running_total_lakh, spent_lakh {a}
(paid out this month by account), skipped [sorted, unique strings]`.

Each event is a dict `{"kind": one of "start", "finance", "waiting for the loan", "stalled", "complete", "open",
"waiting for budget room", "id": project id, "name": project name, "label": label}`. The engine turns them into text
later. Do not write sentences here.

### 6. Tests: `sim/tests/test_development_kit.py` (new)
Use the fixtures for every development test, never the real `projects.yaml` (its numbers are null):
- `sim/tests/fixtures/development_test.yaml`: a copy of `development.yaml` with
  `base_load_mw_1951: 30.0, base_load_growth_pa: 0.10`, private credit
  `{lend_max_lakh_pa: 12.0, loan_years: 5, interest_pa: 0.06, default_pa: 0.02, output_per_lakh_capital: 0.5,
  jobs_per_lakh_capital: 10}`, and risk `default: {delay_median: 1.0, delay_sigma: 0.0, overrun_median: 1.0,
  overrun_sigma: 0.0}`. These numbers are test values only, not research.
- `sim/tests/fixtures/projects_test.yaml`: three projects:
  `hydro_a` (industry_jv, hydro, start "1951-08", cost 120, build 12, fund_share 0.5, power_mw 20, running 0,
  jobs 100, loan_fact {name: wb, ok: ["yes"], refused: ["no"]});
  `plant_b` (industry_jv, fertiliser, start "1951-08", cost 60, build 6, fund_share 1.0, power_need_mw 40,
  output_value 1000, output_unit "t/yr", running 0, jobs 50);
  `college_c` (edu_health, polytechnic, start "1951-08", cost 24, build 6, fund_share 1.0, running 3.0).
- `load` takes both paths, so pass the fixture paths.

```python
def test_commodity_unchanged_before_split():   # 9. real prices: month_step from new_state, 1950-08..1951-07; every out
                                               # key that existed before this task equals the value computed with a cfg
                                               # that has no split/moving_base/interest keys (1e-9); transfer_total 0
def test_split_once():                         # real cfg; run 1950-08..1951-08; at 1951-08 transfer_total ==
                                               # 0.7 * fund_total(1951-07) + 0.7 * duty_total(1951-08) (1e-6), and
                                               # fund_total(1951-08) == 0.3 * fund_total(1951-07) + 0.3 * duty - release
def test_moving_base():                        # moving_base("rubber", "1952-08", 36) == mean of the 36 prices
                                               # 1949-08..1952-07 (1e-12); out["base_kind"] is "moving" at 1952-08 and
                                               # "1949" at 1952-07
def test_minus_months():                       # the three examples in the docstring
def test_inactive_before_act():                # development month_step at "1951-07" -> {"label", "active": False}
def test_credit_shares():                      # transfer 70.0 at 1951-08 -> credited 30.0, 30.0, 10.0 (1e-9)
def test_loan_wait_then_fund():                # facts {} for 24 months: hydro_a waits (status planned, one "waiting for
                                               # the loan" event only); month 25 it starts with fund_covers_loan True and
                                               # fund_need 120.0; with facts {"wb": "yes"} it starts at once, need 60.0
def test_build_and_stall():                    # transfer_lakh = 70.0 / 3 each month, so industry_jv gets 10.0 a month
                                               # (facts {}, so hydro_a waits and pays nothing): plant_b starts 1951-08,
                                               # pays 10.0 a month, complete after 6 paid months; with one month of
                                               # transfer 0.0 in the middle it stalls one month (one "stalled" event)
                                               # and completes a month later
def test_running_cost_cap():                   # college_c complete; revenue_base 2600, revenue_now 2606 -> room 1.9998 < 3.0:
                                               # waits ("waiting for budget room" once); revenue_now 2610 -> opens,
                                               # running_total 3.0, education_running_lakh 3.0
def test_power_factor():                       # hydro_a and plant_b open in 1952-01: supply 58.5, base_load 33.0,
                                               # available 25.5, need 40, factor 0.6375, industry_output plant_b 637.5
def test_private_credit_month():               # account 100.0, outstanding 0: lend 1.0, capital 1.0; the next month with
                                               # outstanding 1.0: defaults 1/600, repay and interest by the formula (1e-12)
def test_null_skips():                         # the real development.yaml and projects.yaml: month_step at 1951-08 with
                                               # transfer 100: no project starts, every project id is in skipped as
                                               # "project.<id>", "private_credit" and "power.base_load" in skipped, the
                                               # accounts hold the 100 split 30:30:10, no error
def test_deterministic():                      # same fixture, same seed (numpy default_rng(7)), with risk sigma 0.2:
                                               # two runs over 24 months give identical outs
```

## Done when
- The suite passes from `sim` (`285 + the new tests`), with the count in the report.
- The report says, for test 9, how many months and keys were compared.
- The report lists any place where this file was unclear and what you did (if you had to choose, you should have
  written BLOCKED instead).

## Context to read first (only these)
- `sim/kerala_sim/world/kits/commodity.py`, `sim/params/commodities.yaml`, `sim/tests/test_world_commodities.py`,
  `sim/kerala_sim/world/drivers.py` (only `price`), `sim/kerala_sim/paths.py`.

## Review
Merged 2026-10-22 by Claude. 13 tests, 298 pass on main after the merge. Claude read the commodity diff and the whole of
`month_step`; both follow the spec. Two harmless deviations, kept: unpriced projects are listed in `skipped` from the
first active month, not only from their start month (the report flags this); the stall counter is stored as
`_stalled_run` in each project's state. The pre-split months are unchanged (test 9: 12 months, 12 keys). Assumptions
A-51a to A-51g registered in sim/ENGINES.md. Next: T-0029 wires the kit into the World.
