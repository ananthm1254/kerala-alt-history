status: done
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude

# T-0029: Development engine v1: the fund kit in the World, with links to the budget, deaths and schools

## Read this first: how to work on this task
- **Follow this file literally.** Every file, class, function name, signature, World key, indicator name, event text and
  test name below is fixed. Do not rename, merge or "improve" them. If something is wrong or impossible, stop and
  write `BLOCKED: <reason>` as the first line of your report. Do not design around a problem.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0029`, branch `agy/T-0029`. **Never read, write, `cd`
  into or run anything inside `C:\Users\anant\OneDrive\...`.**
- **Python:** if `C:\Users\anant\kerala-agy\wt\T-0029\.venv\Scripts\python.exe` does not exist, use
  `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe` **only as the interpreter**,
  always with the working directory `C:\Users\anant\kerala-agy\wt\T-0029\sim`. Never `pip install`.
- **Before you start** run the full suite from `sim` (`python -m pytest -q`; it should say `298 passed`) and write the
  number in the report.
- **Read-only:** `sim/runs/`, `state/`, `timeline/`, `sim/periods/`, the data CSVs, every file not in Scope.
- **Hard constraint:** nothing before **1951-08** may change. Every indicator, event and draw of a World run from
  1947-08 to 1951-07 must be identical with and without this task (test 1 checks it). The real
  `sim/params/projects.yaml` and `development.yaml` have `null` numbers on purpose (research is still running), so
  with the real files no project starts. That is correct; do not fill any number.
- Commit on your branch at the end with the message `T-0029: development engine v1 (World links to budget, deaths, schools)`.

## Scope (the only files you may create or change)
- `sim/kerala_sim/world/engines/development.py` (new)
- `sim/kerala_sim/world/engines/econ.py` (one change, section 3)
- `sim/kerala_sim/world/engines/population.py` (one change, section 4)
- `sim/kerala_sim/world/engines/society.py` (one change, section 5)
- `sim/kerala_sim/world/engines/commodities.py` (one indicator, section 6)
- `sim/params/engines.yaml`, `sim/params/world_modes.yaml` (section 7)
- `sim/tests/test_world_development.py` (new, section 8)
- the task status line (set it to `done`) and `collab/reports/T-0029.md`

## Facts (check them yourself)
- The kit is `kerala_sim/world/kits/development.py` (merged in T-0028): `load(path, projects_path)`, `new_state(cfg)`,
  `month_step(cfg, state, label, transfer_lakh, facts, revenue_now, revenue_base, rng) -> (state, out)`. Read it fully,
  and read `sim/tests/test_development_kit.py` for how it is called. Its fixtures are
  `sim/tests/fixtures/development_test.yaml` and `projects_test.yaml`.
- The commodities engine puts `commodities.month` each month. When active, it has `transfer_total_lakh` (0.0 before
  1951-08).
- The effects engine puts `effects.facts` (a dict name -> value). The econ engine puts `econ.budget` in January:
  a dict with `"year"` and `"revenue"` (Rs lakh), or None.
- A read path starting with `~` means last month's value (`World.get("~x.y", reader)`, KeyError if it does not exist
  yet). The order of engines is the topological order from `reads` (`kerala_sim/world/order.py`); lagged reads add no
  edge.
- Econ (`world/engines/econ.py` `step`) already reads `effects.ledger`: a list of dicts with the fields of
  `econ.ledger.Entry` (`id, year, kind, head, lakh, rename_to, title, source`). It appends each entry whose `year` is
  after the model's current year, and turns any later one into a `ledger_effect_too_late` proposal.
- The World halts at the February 1951 general election (`world.halt` is set by the politics engine). To run past it
  in a test: after `runner.run(w, "1947-08", "1953-01", ...)` returns with `w.halt` set, read the halt label, set
  `w.halt = None` and call `runner.run` again from the next month to the end. Repeat until the end is reached. Write
  in the report every halt you met (label and reason).
- The money in `society` is `state_rs`: nominal rupees a year on state schools, per division
  (`world/engines/society.py` `_policy`). 1 lakh = 100,000 rupees.

## What to build

### 1. `sim/kerala_sim/world/engines/development.py` (new)
```python
"""Development engine v1 (timeline/1951/_year.md part 1, approved 2026-10-22: B1, B4, C1, D1, D2). Runs the
Development Fund kit each month from the commodities transfer; puts the running costs into the budget (a yearly ledger
entry), the health projects' death-rate cut into population, and the education projects' running costs into the
society engine's school spending. A-51c, A-51d, A-51g."""

class Development(BaseEngine):
    key = "development"
    cadence = frozenset({"M"})
    reads = ("commodities.month", "~effects.facts", "~econ.budget")
    writes = ("development.month", "development.health", "development.education", "development.ledger")
```
- `__init__`: `self.cfg = None`, `self.state = None`, `self.history = {}` (label -> out), `self.ledger = []`
  (list of entry dicts), `self.revenue = {}` (year -> revenue in lakh).
- `init(world, tick)`: `self.cfg = devkit.load(devkit.PATH, devkit.PROJECTS_PATH)` (pass the module attributes
  explicitly, so a test can monkeypatch them); `self.state = devkit.new_state(self.cfg)`.
  (`from ..kits import development as devkit`.)
- `_put_quiet(world)`: puts `development.month` = `{"active": False}`, `development.health` =
  `{"cdr_cut_per_1000": 0.0}`, `development.education` = `{"spend_lakh": 0.0}`, `development.ledger` =
  `list(self.ledger)`.
- `load_canon(world, tick, canon)`: `self._put_quiet(world)`; return `Result()`.
- `handover(world, tick, canon)`: pass.
- `step(world, tick, due, rng)`:
  1. If `self.cfg is None`: `self.init(world, tick)`.
  2. `c = world.get("commodities.month", self.key)`; `transfer = float(c.get("transfer_total_lakh", 0.0)) if
     c.get("active") else 0.0`.
  3. `facts`: `world.get("~effects.facts", self.key)` in try/except KeyError -> `{}` (also `{}` if None).
  4. Budget: `b = world.get("~econ.budget", self.key)` in try/except KeyError -> None. If `b` is a dict with `"year"` and
     `"revenue"`: `self.revenue[int(b["year"])] = float(b["revenue"])`.
     `base_year = self.cfg["running_cost_cap"]["revenue_base_year"]`; `revenue_base = self.revenue.get(base_year)`;
     `revenue_now = self.revenue[max(self.revenue)] if self.revenue else None`.
  5. `self.state, out = devkit.month_step(self.cfg, self.state, tick.label, transfer, facts, revenue_now,
     revenue_base, rng)`; `self.history[tick.label] = out`.
  6. If not `out["active"]`: `self._put_quiet(world)`; return `Result()` (no indicators, no events).
  7. **Ledger:** if `tick.month == 12` and `out["running_total_lakh"] > 0`: append to `self.ledger` the dict returned by
     `ledger_entry(tick.year + 1, out["running_total_lakh"])` (below), unless an entry with that id is already there.
  8. Put: `development.month` = out; `development.health` = `{"cdr_cut_per_1000": out["cdr_cut_per_1000"]}`;
     `development.education` = `{"spend_lakh": out["education_running_lakh"]}`; `development.ledger` =
     `list(self.ledger)`.
  9. Return `Result(indicators=..., events=..., assumptions=["A-51c", "A-51d", "A-51g"])` with:
     - indicators (rounded to 1 decimal unless said): `dev_account_edu_health_lakh`, `dev_account_industry_jv_lakh`,
       `dev_account_private_credit_lakh` (from `out["accounts"]`); `dev_spent_lakh` (sum of `out["spent_lakh"]`);
       `dev_running_cost_lakh` (`out["running_total_lakh"]`); `dev_projects_open` (int: count of "open" plus
       "running" in `out["projects"]`); `power_supply_mw` (`out["power"]["supply_mw"]`); `power_factor`
       (`out["power"]["factor"]`, 3 decimals); `dev_jobs` (int, `round(out["jobs"] + out["private"]["jobs"])`);
       `private_credit_capital_lakh` (`out["private"]["capital"]`); `dev_cdr_cut_per_1000` (3 decimals).
     - events: at `tick.label == self.cfg["act_from"]` one event, importance `high`, section `economy`, text exactly
       `"The Kerala Development Fund Act takes effect: 70% of the Commodity Stabilisation Fund passes to the
       Development Fund (education and health 30, industry 30, private credit 10); the reserve keeps 30%."`. Then one
       event for each dict in `out["events"]`, with text `event_text(ev)` (below), section `economy` if the project's
       account is `industry_jv` else `society`, importance `high` for kinds "start" and "open" and `medium` otherwise.
     - Each event dict has the keys `date, y, m, day, section, marker, text, importance, run_id, engine`, as in
       `world/engines/commodities.py` (`date = f"1 {MN[tick.month]}"`, `day = 1`, `marker = "S"`,
       `run_id = getattr(world, "run_id", "")`, `engine = self.key`), plus `"project": ev["id"]` for project events.
- `save(folder)`: `development.json` = `{"state", "history", "ledger", "revenue"}` (revenue keys as strings);
  `load(folder)` reads it back (revenue keys to int) and sets `self.cfg` as in `init` if it is None.

Module-level pure helpers (tested directly):
```python
LEDGER_HEAD = "Development Fund projects: running costs (new)"

def ledger_entry(year: int, running_lakh: float) -> dict:
    """{"id": f"DEV-{year}-running", "year": year, "kind": "set_head", "head": LEDGER_HEAD,
        "lakh": round(running_lakh, 1), "rename_to": None,
        "title": "Running costs of the Development Fund's open schools, colleges and health centres (B4)",
        "source": "timeline/1951/_year.md part 1, B4 (a); world/engines/development.py"}"""

def event_text(ev: dict) -> str:
    """By ev["kind"], with n = ev["name"]:
      "start": f"{n}: work begins."
      "finance": f"{n}: the loan is not available, and the Development Fund pays its share."
      "waiting for the loan": f"{n}: waiting for its loan."
      "stalled": f"{n}: work stalls; the account is short of money."
      "complete": f"{n}: construction is finished."
      "open": f"{n}: opens."
      "waiting for budget room": f"{n}: finished, but waiting for room in the budget for its running costs."
    Any other kind: ValueError."""
```

### 2. Nothing in the kit changes.

### 3. `sim/kerala_sim/world/engines/econ.py`
- `reads = ("effects.ledger", "development.ledger")`.
- In `step`, right after `effects_ledger` is read, read `dev_ledger = world.get("development.ledger", self.key) or []`
  in the same try/except KeyError -> `[]`, and loop over `effects_ledger + dev_ledger` where it now loops over
  `effects_ledger`. Nothing else changes.

### 4. `sim/kerala_sim/world/engines/population.py` (class `PopulationDemography` only)
- Add `reads = ("~development.health",)` and `self.dev_cut = 0.0` in `__init__`.
- In `step`, before `if m == 1 or y not in self.vitals:`, when `m == 1`: read
  `world.get("~development.health", self.key)` in try/except KeyError -> None; `self.dev_cut =
  float(v.get("cdr_cut_per_1000", 0.0)) if v else 0.0`.
- New method, same pattern as `_malaria_shocks`:
```python
def _development_shocks(self, y: int) -> list[dict]:
    """[] if self.dev_cut <= 0. Else one shock: {"id": f"development-health-{y}", "years": [y],
    "engine": "demography", "target": "deaths_mult", "op": "mult",
    "value": 1.0 - (self.dev_cut / 1000.0) / (self.cdr_prev / 1000.0), "kind": "sim"}."""
```
- In `_project`, after `shocks.extend(self._malaria_shocks(y))`, add `shocks.extend(self._development_shocks(y))`.
- Save and load `dev_cut` with the rest (`population.json` key `"dev_cut"`, default 0.0 when loading an old file).

### 5. `sim/kerala_sim/world/engines/society.py`
- Add `"~development.education"` to the class's `reads` tuple (keep `"population.groups"`).
- `_policy(g: dict, extra_rs: float = 0.0) -> dict`: at the end, if `extra_rs > 0`, add to each division's
  `"state_rs"` the amount `extra_rs * pop_d / pop_total`, where `pop_d = sum(g[d].values())` and `pop_total` is the
  sum over divisions. With `extra_rs == 0.0` the result must be exactly what it is today.
- In `step`, where `policy = _policy(g)` is called: read `world.get("~development.education", self.key)` in
  try/except KeyError -> None; `extra = float(v.get("spend_lakh", 0.0)) * 100000.0 if v else 0.0`; call
  `policy = _policy(g, extra)`.

### 6. `sim/kerala_sim/world/engines/commodities.py`
- When active and `out.get("transfer_total_lakh", 0.0) > 0`, add the indicator `fund_transfer_lakh` =
  round(transfer_total, 2). (Before 1951-08 the transfer is 0.0, so nothing is added: the hard constraint.)

### 7. Registry and modes
- `sim/params/engines.yaml`: add after the `commodities` line, same column layout:
  `- {key: development, module: kerala_sim.world.engines.development, class: Development, enabled: true}`
- `sim/params/world_modes.yaml`: add `development` at the end of the engines list of the `"1947-1949"` import rule.

### 8. Tests: `sim/tests/test_world_development.py` (new)
Use one module-level helper that runs a World through the halts:
```python
def _run_through(w, start, end, canon):  # runner.run; while w.halt and the last label in w.history < end: record
                                         # (label, reason), w.halt = None, run again from the next month; return the
                                         # list of halts
```
Two module-scoped fixtures (pytest `scope="module"`, so each World runs once):
- `real_world`: `runner.make_world(seed=1950)`, run 1947-08..1952-12 with `CanonSource()` and the **real** params.
- `fixture_world`: the same, but first monkeypatch (use `pytest.MonkeyPatch.context()` inside the fixture)
  `kerala_sim.world.kits.development.PATH` and `.PROJECTS_PATH` to the two fixture files in `sim/tests/fixtures/`.

```python
def test_unchanged_before_act(real_world):   # 1. a third World with only= every enabled engine key except
                                             # "development" (read the keys from engines.yaml), run 1947-08..1951-07:
                                             # for every label, indicators, events and draws equal real_world's
                                             # (exactly)
def test_no_dev_indicators_before_act(real_world):   # no key starting "dev_" or "power_" and no "fund_transfer_lakh"
                                             # in any month before 1951-08; "dev_account_edu_health_lakh" present
                                             # from 1951-08
def test_split_at_act(real_world):           # at 1951-08: the three dev accounts equal fund_transfer_lakh split
                                             # 30:30:10 (1e-6) (no project starts with the real nulls, so nothing is
                                             # spent); the "Development Fund Act" event is in 1951-08's events
def test_real_nulls_do_nothing(real_world):  # with the real params: dev_projects_open == 0 and dev_running_cost_lakh
                                             # == 0 in every active month; development.ledger empty
def test_fixture_projects(fixture_world):    # with the fixture: plant_b and college_c start in 1951-08 if their
                                             # accounts allow (else later); college_c opens by 1952-12 and
                                             # dev_running_cost_lakh >= 3.0 from its opening month
def test_ledger_into_econ(fixture_world):    # the World's development.ledger has "DEV-1953-running" with lakh 3.0
                                             # (if college_c opened in 1952) and no ledger_effect_too_late proposal
                                             # for it in any month; the econ engine's model.ledger contains it (find
                                             # the engine in w.engines by key)
def test_event_text():                       # each of the 7 kinds gives the exact string above for name "X";
                                             # an unknown kind raises ValueError
def test_ledger_entry():                     # ledger_entry(1953, 3.04) == the dict above with lakh 3.0
def test_development_shocks():               # PopulationDemography with cdr_prev 18.0 and dev_cut 0.9:
                                             # _development_shocks(1953)[0]["value"] == 1 - 0.0009/0.018 (1e-12);
                                             # dev_cut 0.0 -> []
def test_policy_extra_rs():                  # with the 1951 groups of real_world (world.get("population.groups")
                                             # ["next"] at 1951-01 or the society engine's own call): _policy(g, 0.0)
                                             # == _policy(g) exactly; _policy(g, 1e6) adds 1e6 in total across
                                             # divisions, in proportion to population (1e-6)
```
If `test_fixture_projects` cannot be met because the fixture's industry_jv account is too small for plant_b in 1951 (the
account grows each month), assert the weaker statement in the comment ("else later") and write the actual start months
in the report.

## Done when
- The suite passes from `sim` (`298 + the new tests`), with the count and the time in the report.
- The report lists every halt `_run_through` met (label and reason), the fixture projects' start, complete and open
  months, and the 1952 values of `dev_account_*`, `power_factor` and `dev_running_cost_lakh` in `fixture_world`.

## Context to read first (only these)
- `sim/kerala_sim/world/kits/development.py`, `sim/tests/test_development_kit.py`,
  `sim/kerala_sim/world/engines/commodities.py`, `econ.py`, `population.py`, `society.py`, `effects.py`,
  `sim/kerala_sim/world/state.py` (`get`, `snapshot_lag`), `sim/kerala_sim/world/runner.py`,
  `sim/tests/test_world_commodities.py` (how a World run is made in a test).

## Review
Merged 2026-10-22 by Claude. 10 tests, 308 pass on main after the merge. Claude read the econ, population, society and
commodities diffs: as specified. test_ledger_into_econ was adapted because the fixture college never opened (see below),
and adds a direct check of econ with a stub World; accepted. Finding for the user: with the approved cap (B4, A-51c:
one-third of revenue growth since 1951) nothing with a running cost can open in 1952, because E1's ordinary revenue
falls from 2,873 (1951, the boom) to 2,737 lakh (1952). The base year needs the user's decision before part 2.
Also seen: with the moving base the transfers stop after 1952-07 (the boom is over), so the development accounts end
at about Rs 4.7 crore (education and health), 4.3 crore (joint ventures) and 1.5 crore (private credit) in the fixture
run, before spending.
