status: reviewed
runner: cli
model: gemini-3.8-flash-high   <!-- fallback claude-sonnet-4-6 -->
created: 2026-10-22 by Claude (rewritten after T-0006 was merged, with the wiring copied from the 1949 canon scripts)

# T-0007: World adapters for politics, legislature and the economic engine; a 1950 smoke run

## Read this first: how to work on this task
- **Follow this file literally.** File names, class names, state paths and tests are given. Do not rename, add
  features or redesign. If something is wrong or impossible, stop and write `BLOCKED: <reason>` as the first line of
  your report (AGENTS.md rule 6). It is better to stop than to guess about these engines.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0007`, branch `agy/T-0007`. **Never read, write, `cd`
  into or run anything inside `C:\Users\anant\OneDrive\...`.**
- **Python:** `C:\Users\anant\kerala-agy\wt\T-0007\.venv\Scripts\python.exe`; tests from
  `C:\Users\anant\kerala-agy\wt\T-0007\sim`. Never `pip install`.
- **Before you start** run the suite (it should be `134 passed`, or more if T-0008 was merged first: note the number).
- **Do not edit** anything under `sim/kerala_sim/politics/`, `legislature/`, `econ/`, `monthly/`, `sim/periods/`,
  `sim/runs/`, or the World core files (`contract.py`, `state.py`, `runner.py`, `modes.py`, `registry.py`, `order.py`,
  `canon.py`) or the T-0006 adapters. Import them. Canon run folders are read-only.
- **Nothing you produce is canon.** The 1950 run is a smoke test, tagged `smoke`. Do not write any timeline or wiki
  text and do not interpret the results.
- Commit on your branch at the end: `T-0007: politics, legislature and econ adapters`.

## Goal
Wrap the three big existing engines so the World can run a year natively after the approved years. Proof: import the
approved months 1947-08..1949-12 for every engine, hand over at January 1950, and run 1950 natively to the end
without errors and with sane outputs.

## Scope (the only files you may create or change)
- `sim/kerala_sim/world/engines/econ.py`
- `sim/kerala_sim/world/engines/politics.py`
- `sim/kerala_sim/world/engines/legislature.py`
- `sim/params/world_adapters.yaml`
- `sim/params/engines.yaml` (add 3 lines)
- `sim/params/world_modes.yaml` (edit the import rule only)
- `sim/kerala_sim/world/README.md` (add a section "Politics, legislature and econ adapters")
- `sim/tests/test_world_big.py`
- (plus the task status line and `collab/reports/T-0007.md`)

## How the 1949 canon drove these engines (copy this wiring)
From `sim/periods/y1949_canon.py` (politics, each month) and `sim/periods/y1949_leg.py` (legislature):
```python
# politics, once a month (y1949_canon.py around line 296)
inp = {"growth": growth_ph, "inflation": float(max(0.0, infl_yoy)), "union": 0.37, "lang_status": 0.7,
       "food": float(food["shortfall"] + 0.5 * food["open_market_premium"])}
pw.year = y + (m - 1) / 12
pw.step(1 / 12, {**inp, "events": evs, "policy_effects": list(pw.policies_in_force)}, rng_pol, auto=True,
        legitimacy=pw.legitimacy())
new_props = pw.proposals[props_seen:]; props_seen = len(pw.proposals)
approval = pw.approval()
# indicators (around line 330): govt_approval_pct, intention_ksc, intention_cpk, unrest  -- copy their rounding
# legislature, once a month (y1949_leg.py lines 75-90)
leg.house.approval = approval_pct / 100
leg.house.unrest = unrest
r = leg.step((y, m), rng, shocks)          # r = {"indicators", "events", "proposals", "state"}
# budget into the legislature (y1949_leg.py line 57)
fiscal = {"label": "ME 1125", "unit": "lakh", "revenue": round(B["revenue_total"]), "expenditure": round(B["expenditure_total"]),
          "heads": {k: round(v) for k, v in B["expenditure"].items()}, "source": "..."}
leg.set_fiscal(1949, fiscal)
```
`growth_ph` in 1949 was the econ engine's growth of GDP per head for the year; `infl_yoy` the Kerala CPI over the
same month a year earlier minus 1.

## Files to write

### 1. `sim/params/world_adapters.yaml`
```yaml
# Constants the World adapters pass to the wrapped engines (A-WO3). Values as in the 1949 canon (sim/periods/y1949.py).
politics:
  union: 0.37          # A-L2: organised share of modern workers (1949 value, held until the labour engine, P3)
  lang_status: 0.7     # as in 1947-49
  food_premium_weight: 0.5
econ:
  mode: sovereign
  seed: 0              # the econ engine's own seed (its draws are internal; A-WO2)
```

### 2. `engines/econ.py` → `class EconAnnual`
`key = "econ"`, `cadence = frozenset({"A"})`, `calendar_keys = ("econ", "macro", "fiscal", "trade", "firms",
"labour", "migration")`, `writes = ("econ.year", "econ.politics_inputs", "econ.budget", "econ.check")`.
- Holds on the engine: `self.model` (`kerala_sim.econ.pipeline.Model`) and `self.states` (dict year → state returned
  by `advance()`).
- `_ensure_model(year)`: if no model yet, `self.model = Model.new(mode="sovereign", seed=<yaml seed>)`. Then call
  `self.states[self.model.core.year + 1] = self.model.advance()` — **first open `econ/pipeline.py` and check** what
  `Model.new` sets as `core.year` and what `advance()` returns and which year it belongs to; write the correct
  bookkeeping so that `self.states[Y]` is the state for year `Y`, and say in the report what you found. Advance until
  `Y` is in `self.states`.
- `step` (runs in January only, by cadence): `_ensure_model(tick.year)`; then put:
  - `econ.year`: a plain dict for the year from `pipeline.annual({Y: state})` (one row as a dict; if `annual` needs
    more, read it and adapt; floats only);
  - `econ.politics_inputs`: `feeds.politics_inputs(self.states, Y)`;
  - `econ.budget`: if `self.model.core.year == Y`, `b = feeds.budget_document(self.model, Y)` as the plain dict
    `{"year": Y, "label": b.label, "unit": "lakh", "revenue": round(b.revenue_total), "expenditure":
    round(b.expenditure_total), "heads": {k: round(v) for k, v in b.expenditure.items()}, "source": "econ engine"}`;
    otherwise `None`.
  Return `Result(indicators={"econ_gdp_crore": ..., "econ_growth_per_head": econ.politics_inputs["growth"]},
  assumptions=["A-WO2"])` (take the GDP column name from `annual`'s output).
- `load_canon`: nothing to set; return `Result()`.
- `handover(world, tick, canon)`: `_ensure_model(tick.year - 1)` so the model has run to the last canon year; put
  `econ.check` = a dict comparing the econ engine's budget for that year with the canon budgets
  (`canon.run_for(prev).budgets()`: report each canon budget's `revenue_total` and `expenditure_total` beside the
  econ values, no override). Register A-WO2 in the docstring: "After handover the econ engine's own fiscal state is
  used; canon budget files are compared (econ.check), not imposed."
- `save`/`load`: pickle is not allowed; save only `econ.year` etc. (already in World state). On `load`, set
  `self.model = None` and note in the docstring that a loaded World rebuilds the econ model by re-running from 1948
  (deterministic) at the next January.

### 3. `engines/politics.py` → `class Politics`
`key = "politics"`, `cadence = frozenset({"M"})`, `calendar_keys = ("politics", "opinion", "government",
"elections")`, `reads = ("econ.politics_inputs", "agriculture.food", "money.month")`,
`writes = ("politics.approval", "politics.intention", "politics.unrest", "politics.proposals_seen")`.
- Holds `self.pw` (`PoliticalWorld`) and `self.cpi_hist` (list of Kerala CPI by month).
- `load_canon`: from `canon.month(tick.label).record`: append `record["money"]["cpi_kerala"]` to `self.cpi_hist`;
  put `politics.approval = record["indicators"]["govt_approval_pct"]`, `politics.intention =
  {"kerala_state_congress": ind["intention_ksc"], "communist_party": ind["intention_cpk"]}`,
  `politics.unrest = ind["unrest"]`. Return `Result()` (**no indicators**: the canon engine already re-emits them).
- `handover`: the previous label must be the **last month of a canon span** (`canon.last_label(prev) == prev`);
  otherwise raise `ModeError("politics handover only at the end of an approved span")`. Then
  `self.pw = PoliticalWorld.load(canon.run_for(prev).politics_dir())`; put `politics.proposals_seen = len(self.pw.proposals)`.
- `step`: build `inp` exactly as the wiring above with:
  - `growth = world.get("econ.politics_inputs", self.key)["growth"]`;
  - `cpi = world.get("money.month", self.key)["cpi_kerala"]`; append to `self.cpi_hist`;
    `infl_yoy = cpi / self.cpi_hist[-13] - 1` if at least 13 values else 0.0; `inflation = max(0.0, infl_yoy)`;
  - `food = world.get("agriculture.food", self.key)`; `food_in = food["shortfall"] + 0.5 * food["open_market_premium"]`;
  - `union`, `lang_status` from `world_adapters.yaml`; `events = []`.
  Then `self.pw.year = y + (m - 1) / 12`; `self.pw.step(1 / 12, {...}, rng, auto=True, legitimacy=self.pw.legitimacy())`.
  New proposals since `politics.proposals_seen` → each becomes a `Result.proposals` item (`{"engine": "politics",
  **p}`) and a draw `{"kind": "politics", "p": p["p"], "outcome": p["kind"], "text": p["text"], "id": p["id"],
  "proposal": True}` (as the canon did). Update `politics.proposals_seen`.
  Put approval, intention (`self.pw.intention()`, a dict party → share), unrest. Return indicators
  `govt_approval_pct`, `intention_ksc`, `intention_cpk`, `unrest`, with the canon's rounding (look at
  `y1949_canon.py` around line 330).
- **Elections are not run in this task.** If `self.pw.due(y)` is true or a due item has `d.engine == "elections"`,
  add one proposal `{"engine": "politics", "kind": "general_election_due", "text": "General election due (run by
  the elections task; stops for the user)", "p": 1.0, "id": f"election-due-{y}"}` once per year and do nothing else.
- `save(folder)`: `self.pw.save(folder)` and `cpi_hist.json`; `load(folder)`: `PoliticalWorld.load(folder)` and the
  list.

### 4. `engines/legislature.py` → `class LegislatureMonthly`
`key = "legislature"`, `cadence = frozenset({"M"})`, `calendar_keys = ("legislature", "legislation")`,
`reads = ("politics.approval", "politics.unrest", "econ.budget")`, `writes = ("legislature.stats",)`.
- Holds `self.leg` (`kerala_sim.legislature.engine.Legislature`).
- `load_canon`: return `Result()` (canon events are re-emitted by `canon`; leg events stay in the leg run).
- `handover`: same span-end rule as politics (raise `ModeError` otherwise);
  `self.leg = Legislature.load(canon.run_for(prev).legislature_state())`.
- `step`: `self.leg.house.approval = world.get("politics.approval", self.key) / 100`;
  `self.leg.house.unrest = world.get("politics.unrest", self.key)`; in January, if `econ.budget` is not None and
  `str(y)` not in `self.leg.fiscal`, `self.leg.set_fiscal(y, <econ.budget without "year">)`;
  `r = self.leg.step((y, m), rng, [])`; for each event set `e["period"] = e["iso"][:7]` (as the canon did);
  return `Result(events=r["events"], proposals=[{"engine": "legislature", **p} for p in r["proposals"]],
  indicators=r["indicators"])`; put `legislature.stats = self.leg.stats.get(str(y), {})`.
- `save(folder)`: `self.leg.save(folder / "legislature_state.json")`; `load`: `Legislature.load(...)`.

### 5. `sim/params/engines.yaml`: add, after `money` and `festivals`, in this order
```yaml
- {key: econ,        module: kerala_sim.world.engines.econ,        class: EconAnnual,         enabled: true}
- {key: politics,    module: kerala_sim.world.engines.politics,    class: Politics,           enabled: true}
- {key: legislature, module: kerala_sim.world.engines.legislature, class: LegislatureMonthly, enabled: true}
```

### 6. `sim/params/world_modes.yaml`
Add `econ, politics, legislature` to the engines list of the first (1947–1949 import) rule. Nothing else.

### 7. README section
A table for the three engines (key, owns, native, import, handover) and three lines: elections are not run yet;
narrative events (the canon scripts' `evs`) do not exist natively yet (they come with the K1 and K7 kits in P1);
handover is only allowed at the end of an approved span.

## Tests: `sim/tests/test_world_big.py`
Use `runner.make_world(seed=1950)` (all enabled engines, the real modes file) and `canon = CanonSource()`. Running
the whole chain takes time: build it **once** in a module-scoped fixture that runs 1947-08..1950-12 with
`calendar_fn=None` (the real calendar) and returns the world. Restore `eco.WPI_ANCHORS` after the module (the money
engine changes it; copy the fixture pattern from `test_world_monthly.py`).
```python
def test_order():                          # econ before politics before legislature; agriculture and money before politics
def test_import_unchanged(world):          # for every 1947-08..1949-12 label, world.history[l]["events"/"draws"/"indicators"]
                                           # equal the canon month record's (the big engines add nothing in import)
def test_1950_ran(world):                  # 12 records for 1950; by_engine["politics"]["mode"] == "native" and stepped
def test_1950_approval_range(world):       # 0 <= govt_approval_pct <= 100 every 1950 month
def test_1950_intention(world):            # intention_ksc, intention_cpk in [0, 1] and their sum <= 1 + 1e-9
def test_1950_econ(world):                 # world.state["econ"]["year"] exists; econ.politics_inputs has "growth";
                                           # econ.check exists and has the canon ME 1125 budget's totals in it
def test_1950_legislature(world):          # at least one month of 1950 has leg_sittings > 0 in its indicators
def test_handover_mid_span_refused():      # Modes: politics import 1947-08..1948-06 then native: step 1948-07 raises ModeError
def test_save_load(world, tmp_path):       # world.save(tmp_path); World.load(...) with fresh engines; politics state
                                           # (approval) and legislature stats equal
```

## Done when
- All tests pass and the full suite passes (report the count).
- The smoke run completes:
  `..\.venv\Scripts\python.exe -m kerala_sim.world run 1947-08 1950-12 --seed 1950 --tag smoke --no-log`
  Report its run id, paste the 1950 rows of its `indicators.csv` (columns `period, cpi_1939_100,
  govt_approval_pct, intention_ksc, intention_cpk, unrest, leg_sittings, econ_gdp_crore` where present) and the
  `econ.check` dict. Leave the run folder untracked.
- The report states what you found about `Model.new` / `advance()` year bookkeeping, and every place where you had to
  interpret this spec.

## Checks to run (from `C:\Users\anant\kerala-agy\wt\T-0007\sim`)
- `..\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`
- the smoke run above
- `git -C C:\Users\anant\kerala-agy\wt\T-0007 status --short`

## Context to read first (only these)
- `sim/kerala_sim/world/README.md`, `contract.py`, `runner.py`, `canon.py`, `errors.py`, and the T-0006 adapters
  `engines/agriculture.py`, `engines/money.py` (the pattern to follow)
- `sim/kerala_sim/politics/README.md`; `politics/world.py`: `step`, `approval`, `intention`, `unrest`,
  `legitimacy`, `due`, `save`, `load`, `proposals`, `policies_in_force`
- `sim/kerala_sim/legislature/README.md`; `legislature/engine.py`: `step`, `set_fiscal`, `save`, `load`, `house`,
  `fiscal`, `stats`
- `sim/kerala_sim/econ/STATUS.md` (top section only); `econ/pipeline.py`: `Model.new`, `advance`, `run`, `annual`;
  `econ/feeds.py`: `politics_inputs`, `budget_document`
- `sim/periods/y1949_canon.py` lines 180–340 and `sim/periods/y1949_leg.py` lines 54–107 (the wiring)
- `sim/tests/test_world_monthly.py` (fixture pattern)

## Review
Merged 2026-10-22 by Claude. To spec; 9 tests; 157 pass on main. Smoke run `world-1947-08_1950-12-smoke-s1950` (left in the
worktree, not canon) imports 1947-49 unchanged and runs 1950 natively. Findings for the next phases: (1) 1950 prices are
flat because the WPI anchors end in Dec 1949 (P2-3 must feed T-0010's real series); (2) econ's 1949 revenue matches the
canon budget (Rs 2,323 vs 2,322 lakh) but spending is Rs 2,170 vs 2,359 lakh: the approved 1949 spending decisions
(missions, malaria, the Constituent Assembly) are not in econ's fiscal state, so a policy ledger must feed econ (new
P2-5); (3) politics is nearly static in 1950 (approval 37.4 to 37.0) with no narrative events: K1/K7 (P1) supply them;
(4) elections are flagged, not run: an elections adapter is needed before 1951 (new P1-7).
