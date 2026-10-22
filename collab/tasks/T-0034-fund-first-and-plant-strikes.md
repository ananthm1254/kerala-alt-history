status: done
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude
parallel: runs at the same time as T-0033 (research only; no shared files)

# T-0034: Start on the fund and repay from later finance (H1); strikes in the new plants (H6)

## Read this first: how to work on this task
- **Follow this file literally.** Every file, function name, signature, YAML key, dict key, event text and test name
  below is fixed. Do not rename, merge or "improve" them. If something is wrong or impossible, stop and write
  `BLOCKED: <reason>` as the first line of your report. Do not design around a problem.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0034`, branch `agy/T-0034`. **Never read, write, `cd`
  into or run anything inside `C:\Users\anant\OneDrive\...`.**
- **Python:** if `C:\Users\anant\kerala-agy\wt\T-0034\.venv\Scripts\python.exe` does not exist, use
  `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe` **only as the interpreter**,
  always with the working directory `C:\Users\anant\kerala-agy\wt\T-0034\sim`. Never `pip install`.
- **Before you start** run the full suite from `sim` (`python -m pytest -q`; it should say `326 passed`) and write the
  number in the report.
- **Read-only:** `sim/runs/`, `state/`, `timeline/`, `sim/periods/`, the data CSVs, every file not in Scope.
- **Hard constraints:**
  - (a) Every World indicator, event, draw and proposal **before 1951-08** is identical with and without this task.
  - (b) A project without `start_before_finance` behaves exactly as today.
  - (c) With `plant_strikes` absent from the config, nothing changes: no new random draws.
- Commit on your branch at the end with the message `T-0034: start on the fund, repay from finance; plant strikes`.

## Scope (the only files you may create or change)
- `sim/kerala_sim/world/kits/development.py`
- `sim/kerala_sim/world/engines/development.py`
- `sim/kerala_sim/world/engines/hazards.py` (one new World key, section 3)
- `sim/params/projects.yaml` (one key on one project, section 4)
- `sim/params/development.yaml` (one block, section 4)
- `sim/tests/fixtures/projects_fundfirst_test.yaml` (new)
- `sim/tests/test_development_fundfirst.py` (new)
- the task status line (set it to `done`) and `collab/reports/T-0034.md`

## Goal (approved by the user 2026-10-22, timeline/1951/_year.md part 2)
- **H1 (b):** the Sengulam hydro scheme starts in August 1951 on the Development Fund's own money. A World Bank loan or
  a Canadian grant that is secured later **repays the fund** its share (the money goes back into the project's
  account). A secured loan then counts as debt from that year.
- **H6 (a):** each open new industrial plant can be stopped by a strike. Its monthly chance follows the World's strike
  climate (the same multipliers as the strike hazard: the CPK's line, the price squeeze, the Minimum Wages Act) at 0.7
  times a plant base rate. A strike stops the plant's output for that month.

## What to build

### 1. `start_before_finance` (kit, `month_step`, step 4)
For a planned project with `finance` **and** `start_before_finance: true`, once the cost, build and start checks pass:
- Check its finance entries exactly as today (secured, refused or waiting, with the same events), **but do not wait**:
  start the project in the same month even if some entries are still `"pending"`.
- At the start: `fund_need = cost_actual * (1 - sum of the shares of the entries already secured)`. For entries
  already secured of a DEBT_KIND, add the loan as today.
- Mark the project's state `"fund_first": True`.

New **step 4b**, right after step 4. For every project with `fund_first` True whose status is `"building"`,
`"complete"` or `"open"`, and for each of its entries still `"pending"`, run the same check as in step 4:
- If `v in ok`: status `"secured"`. Then `amount = cost_actual * share`; `accounts[p["account"]] += amount`;
  `out["reimbursed_lakh"] += amount`. For a DEBT_KIND, append the loan with `"start_year": int(label[:4])`. Events:
  `"finance secured"` (as today) and `"repaid"` (with `"source"` and `"amount"`).
- If `v in refused` or `finance_wait[i] >= wait_max_months`: status `"refused"` (event `"finance refused"`).
- Else `finance_wait[i] += 1` (no event).

`out` gains `"reimbursed_lakh"` (0.0 when none).

### 2. Plant strikes (kit)
A new optional config block in `development.yaml`:
```yaml
plant_strikes:                      # H6 (a), approved 2026-10-22; A-51s (Claude, weak): the base rate
  factor: 0.7                       # approved: 0.7 times the World's rate
  base_pa: 0.25                     # strikes a year in one new plant before the World's multipliers (weak)
```
- `month_step` gains a keyword argument `strike_mult: float = 1.0` (the product of the World's strike multipliers this
  month).
- In step 7 (outputs), if `cfg.get("plant_strikes")` is truthy: for each open project of INDUSTRY_KINDS **in YAML order**,
  `p_month = 1 - exp(-(factor * base_pa * strike_mult) / 12)`; draw `u = rng.random()`; if `u < p_month`, that
  project's `industry_output` is 0.0 this month, and add an event `{"kind": "strike", "id", "name", "label"}`. If the
  block is absent, draw nothing (hard constraint c).
- `out` gains `"strikes": [project ids struck this month]`.

### 3. The World's strike multiplier (hazards engine)
In `world/engines/hazards.py` `step`, after `self.ctx` is built: compute
`mult = product of multipliers(self.cat.hazards["strike"], self.ctx, tick.year, tick.month).values()` (import
`multipliers` from `..kits.hazard`) and `world.put("hazards.strike_mult", float(mult), self.key)`. Add
`"hazards.strike_mult"` to `writes`. In `load_canon` also put `hazards.strike_mult` = 1.0. This consumes no random
numbers.

### 4. The engine and the parameters
- `world/engines/development.py`: add `"~hazards.strike_mult"` to `reads`. Read it in try/except KeyError -> 1.0 (also
  1.0 if None) and pass it as `strike_mult=` to `devkit.month_step`. `event_text` gains:
  - `"repaid"`: `f"{n}: {src} repays the Development Fund Rs {ev['amount']:.0f} lakh, its share of the cost."`
  - `"strike"`: `f"{n}: a strike stops work for the month."`
  Event importance `medium`. New indicators (when active): `dev_reimbursed_lakh` (1 decimal) and `dev_plant_strikes`
  (int, `len(out["strikes"])`).
- `sim/params/projects.yaml`: add `start_before_finance: true` to the `hydro_sengulam` line only, inside its braces
  just after `start: "1951-08",`. Change nothing else in the file.
- `sim/params/development.yaml`: add the `plant_strikes` block above at the end of the file, exactly as shown.

### 5. Fixture and tests
`sim/tests/fixtures/projects_fundfirst_test.yaml`: one project `dam_f` (industry_jv, hydro, start "1951-08",
cost_lakh 120, build_months 12, power_mw 20, running_cost_lakh 0, jobs 100, `start_before_finance: true`, finance:
world_bank loan share 0.40, fact `wb`, ok ["yes"], refused ["no"], wait_max_months 24, rate 4.0, maturity 20, grace 5).
Add `plant_x`: industry_jv, fertiliser, start "1951-08", cost_lakh 30, build_months 2, fund_share 1.0,
power_need_mw 0, output_value 100, output_unit "t", running_cost_lakh 0, jobs 10. Use
`tests/fixtures/development_test.yaml` (risk sigma 0) as the config, with `plant_strikes` added in the test (a copied
dict) where needed.

`sim/tests/test_development_fundfirst.py`:
```python
def test_starts_without_waiting():   # facts {} at 1951-08: dam_f status "building", fund_need 120.0, finance {"0":
                                     # "pending"}, one "waiting for finance" event
def test_repaid_when_secured():      # run it with facts {} to 1952-03, then facts {"wb": "yes"} at 1952-04: event
                                     # "repaid" with amount 48.0; reimbursed_lakh 48.0; the industry_jv account rises
                                     # by 48.0 that month (beyond the month's credit and spending); one loan, principal
                                     # 48.0, start_year 1952
def test_refused_no_repay():         # facts {"wb": "no"} in 1952-01: status "refused", no "repaid", no loan
def test_timeout():                  # facts {} for 25 months: the entry becomes "refused" when finance_wait reaches 24
def test_old_projects_unchanged():   # the fixture of tests/test_development_finance.py (dam_x, no start_before_finance):
                                     # month-by-month outs equal those of the code before this task (compare with a
                                     # saved run: rerun the same calls with plant_strikes absent; the outs must match
                                     # the values asserted in test_development_finance.py)
def test_no_draws_without_block():   # with plant_strikes absent, a generator passed to month_step is not advanced
                                     # (compare rng.random() after the call with a fresh generator of the same seed
                                     # advanced only by draw_build's draws: with risk sigma 0 there are none)
def test_strike_stops_output():      # plant_x open; plant_strikes {factor 1.0, base_pa 1e9}: output 0.0 and one
                                     # "strike" event; with base_pa 0.0: output 100.0 and no strike
def test_strike_mult_from_hazards(): # a World run 1947-08..1951-09 (halt-clearing helper as in test_world_development):
                                     # every native month has hazards.strike_mult > 0; equal to the product of the
                                     # strike multipliers (recompute with kits.hazard.multipliers on the engine's ctx)
def test_unchanged_before_act():     # World run to 1951-07 with and without this task's development changes
                                     # (monkeypatch devkit.PATH to a copy of development.yaml without plant_strikes and
                                     # PROJECTS_PATH to a copy of projects.yaml without start_before_finance): identical
                                     # indicators, events and draws
def test_event_texts():              # the two new texts for name "X", source "world_bank", amount 48.0
```

## Done when
- The suite passes from `sim` (`326 + the new tests`), with the count in the report.
- The report gives, for a World run from the saved 1950 World (`periods/y1951.py` `load_world(1951)`, run 1951-03 to
  1954-12), Sengulam's start month, its open month if any, the reimbursed amount and the number of plant strikes.

## Context to read first (only these)
- `sim/kerala_sim/world/kits/development.py`, `sim/kerala_sim/world/engines/development.py`,
  `sim/kerala_sim/world/engines/hazards.py`, `sim/kerala_sim/world/kits/hazard.py` (`multipliers`),
  `sim/tests/test_development_finance.py`, `sim/tests/test_world_development.py`, `sim/periods/y1951.py`.

## Review
Merged 2026-10-22 by Claude. 10 tests, 336 pass on main after the merge. Claude read the report and the kit's new step 4b. Seed 1951 from the saved 1950 World: Sengulam starts in 1951-08 but stalls 15 months because the industry account cannot carry it alongside FACT and the rare-earths plant (cost Rs 755 lakh with the overrun); Canada's grant repaid Rs 113 lakh in 1952-11; no plant strike in 1951-54. A-51s (plant strike base 0.25 a year) to register.
