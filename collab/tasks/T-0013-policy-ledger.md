status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude
parallel: runs at the same time as T-0011 (no shared files)

# T-0013: Policy ledger into the economic engine (P2-5)

## Read this first: how to work on this task
- **Follow this file literally.** Every file, function name, signature, YAML key and test name below is fixed. Do not
  rename, merge or "improve" them. If something is wrong or impossible, stop and write `BLOCKED: <reason>` as the
  first line of your report (AGENTS.md rule 6). Do not design around a problem.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0013`, branch `agy/T-0013`. **Never read, write, `cd`
  into or run anything inside `C:\Users\anant\OneDrive\...`.**
- **Python:** `C:\Users\anant\kerala-agy\wt\T-0013\.venv\Scripts\python.exe`; run tests from
  `C:\Users\anant\kerala-agy\wt\T-0013\sim`. Never `pip install`.
- **Before you start** run the full suite from `sim`: `..\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`.
  It should say `157 passed`. Write the number in your report.
- **Read-only:** everything under `sim/runs/`, `state/`, `timeline/`, `sim/periods/`. **Behaviour without a ledger must
  not change at all**: the canon scripts call `feeds.run_canon(1949, seed=1949)` and must get the same numbers as now.
- Commit on your branch at the end with the message `T-0013: policy ledger in econ`.

## Goal
The World's econ engine (E1) produces a 1949 budget whose revenue matches the approved ME 1125 budget but whose
spending is Rs 2,170 lakh instead of the approved Rs 2,359 lakh. The difference is four approved decisions that E1 does
not model and that the canon script `sim/periods/y1949_canon.py` (`budget_1125`, lines about 162-181) added by hand:
defence at full strength (293 lakh), three new missions (+9 lakh), the Constituent Assembly (6 lakh), malaria control
(15 lakh). This task makes those decisions **data** (a policy ledger) that the econ model applies to its own fiscal
state in the year named, so that (a) E1 + ledger reproduces the approved 1949 budget exactly, and (b) from 1950 the
spending (and the debt it adds) carries forward inside the model instead of being lost.

## Scope (the only files you may create or change)
- `sim/kerala_sim/econ/ledger.py` (new)
- `sim/params/policy_ledger.yaml` (new; content given below, copy it exactly)
- `sim/kerala_sim/econ/pipeline.py` (only the changes in step 3)
- `sim/kerala_sim/econ/feeds.py` (only the `run_canon` change in step 4)
- `sim/kerala_sim/world/engines/econ.py` (only `_ensure_model`, step 5)
- `sim/params/world_adapters.yaml` (only the `econ:` block, step 5)
- `sim/tests/test_policy_ledger.py` (new)
- plus the task status line and `collab/reports/T-0013.md`

## Facts (check them yourself before coding)
- `sim/runs/month-1949-s1949/budget_1125.json` is the approved budget: `revenue`, `expenditure`, `capital` (dicts head
  -> Rs lakh), `revenue_total` 2322.2314324658705, `expenditure_total` 2359.4096191480385, and `adds_to_e1` (what the
  canon script added to E1: defence 159.37129713330614, missions 9.0, Constituent Assembly 6.0, malaria 15.0).
- `feeds.budget_document(feeds.run_canon(1949, seed=1949), 1949)` today gives revenue 2322.231..., expenditure
  2170.038..., with the head `"foreign service, dues, Reserve Bank (5 missions)"` and `"the Kerala Defence Force"`.
- In `econ/fiscal.py`: `FiscalState.spend` is a dict head -> numpy array of shape (D,) in **Rs crore**; `budget()`
  turns crore into lakh (x 100). `fs.debt` is (D,) crore; `fs.gap = (fs.rev_spend + fs.capital - fs.revenue) /
  fs.revenue`. In sovereign mode `fiscal.step` grows each head in `fs.spend` from last year's value, so a head the
  ledger sets in 1949 carries into 1950 by the normal rule.
- In `econ/pipeline.py`, `Model.advance` calls `fs = fiscal.step(...)` and on the next line does
  `self.fs, self.core = fs, core`, then `s = self._assemble(core, fs, firm_row=fr)`.

## Files to write

### 1. `sim/params/policy_ledger.yaml` (copy exactly)
```yaml
# Policy ledger (sim/BUILD-PLAN.md P2-5): approved fiscal decisions that the econ engine (E1) does not model, applied to
# its fiscal state in the year named, right after fiscal.step (kerala_sim.econ.ledger.apply). Amounts in Rs lakh (the
# budget document's unit). The fiscal state carries forward, so a head set in 1949 grows by the normal spending rule
# from 1950 (A-LG2). kinds: set_head (head := lakh) | add_to_head (head += lakh; optional rename_to) | drop_head.
# Every entry names the approved decision it comes from; a new entry needs the user's approval of the decision first.
entries:
  - id: PL-1949-01
    year: 1949
    kind: set_head
    head: "the Kerala Defence Force"
    lakh: 293.0
    title: "Defence option B at full strength (about 6,200 regulars and 6,200 reservists)"
    source: "sim/periods/y1947_1948_canon.py DEF_FULL (approved option B); sim/periods/y1949_canon.py budget_1125"
  - id: PL-1949-02
    year: 1949
    kind: add_to_head
    head: "foreign service, dues, Reserve Bank (5 missions)"
    rename_to: "foreign service, dues, Reserve Bank (8 missions)"
    lakh: 9.0
    title: "Three new resident missions at Rs 3 lakh each"
    source: "sim/periods/y1949.py MISSION_COST; sim/periods/y1949_canon.py budget_1125"
  - id: PL-1949-03
    year: 1949
    kind: set_head
    head: "the Constituent Assembly"
    lakh: 6.0
    title: "The Constituent Assembly (first sat February 1949; continues while it sits, median adoption mid-1951)"
    source: "timeline/1949/_year.md (approved); sim/periods/y1949_canon.py budget_1125. Ending it is a later entry."
  - id: PL-1949-04
    year: 1949
    kind: set_head
    head: "malaria control (new)"
    lakh: 15.0
    title: "Malaria-control programme"
    source: "sim/periods/y1949.py MALARIA; sim/periods/y1949_canon.py budget_1125"
```

### 2. `sim/kerala_sim/econ/ledger.py`
```python
"""Policy ledger (sim/BUILD-PLAN.md P2-5): approved fiscal decisions as data, applied to E1's fiscal state.

A-LG1: a ledger amount is the approved budget-document amount for its year (Rs lakh), applied after fiscal.step in
    that year; the debt takes the difference (everything the state spends is borrowed or taxed; nothing is hidden).
A-LG2: after its first year a ledger head follows E1's normal spending rule (nominal GDP growth ^ spend_eps, default
    1.0), like every other head.
Sovereign mode only; the real mode's spending comes from data shares and ignores the ledger.
"""
KINDS = ("set_head", "add_to_head", "drop_head")
PATH = SIM / "params" / "policy_ledger.yaml"

@dataclass(frozen=True)
class Entry:
    id: str
    year: int
    kind: str
    head: str
    lakh: float = 0.0
    rename_to: str | None = None
    title: str = ""
    source: str = ""

def load(path: Path | None = None) -> list[Entry]:
    """Read the YAML (utf-8). Raise ValueError if a kind is not in KINDS, an id repeats, or set/add has no lakh."""

def entries_for(entries: list[Entry], year: int) -> list[Entry]:
    """The entries with entry.year == year, in file order."""

def apply(fs, year: int, entries: list[Entry]) -> list[dict]:
    """Apply this year's entries to fs (a fiscal.FiscalState) in place. For each entry, in order:
    set_head:    old = fs.spend.get(head, zeros); fs.spend[head] = np.full(fs.debt.shape, lakh / 100); delta = new - old
    add_to_head: old = fs.spend[head] (KeyError -> ValueError naming the entry); new = old + lakh / 100;
                 if rename_to: del fs.spend[head]; fs.spend[rename_to] = new; else fs.spend[head] = new; delta = lakh/100
    drop_head:   old = fs.spend.pop(head) (missing -> ValueError); delta = -old
    After all entries: fs.debt = fs.debt + total delta; fs.gap = (fs.rev_spend + fs.capital - fs.revenue) / fs.revenue.
    Return [{"id", "kind", "head", "delta_lakh": float(delta[0] * 100)}] in order. No entries -> [] and fs untouched."""
```
Imports: `from dataclasses import dataclass`, `from pathlib import Path`, `numpy as np`, `yaml`, `from ..paths import SIM`.

### 3. `sim/kerala_sim/econ/pipeline.py` (these changes only)
- Add two fields at the **end** of the `Model` dataclass (after `survey: float = 1.0`):
  `ledger: list = field(default_factory=list)` and `ledger_notes: dict = field(default_factory=dict)`.
- `Model.new(...)`: add a last keyword parameter `ledger: list | None = None`; after `m` is built, set
  `m.ledger = list(ledger or [])`.
- `Model.advance`: directly after the line `fs = fiscal.step(...)` (before `self.fs, self.core = fs, core`) add:
  ```python
  if self.ledger and self.mode == "sovereign":
      self.ledger_notes[year] = ledger_mod.apply(fs, year, ledger_mod.entries_for(self.ledger, year))
  ```
  with `from . import ledger as ledger_mod` among the imports at the top.
- `run(...)`: add a last keyword parameter `ledger: list | None = None` and pass it to `Model.new(..., ledger=ledger)`.

### 4. `sim/kerala_sim/econ/feeds.py`
`run_canon(to_year, D=1, seed=0, policy=None, ledger=None)`: pass `ledger=ledger` to `pipeline.run`. Add one sentence
to its docstring: "``ledger``: policy-ledger entries (econ.ledger.load()); None = E1 alone, as the canon scripts use it."

### 5. World wiring
- `sim/params/world_adapters.yaml`, the `econ:` block becomes (keep the other blocks as they are):
  ```yaml
  econ:
    mode: sovereign
    seed: 1949           # the seed the approved 1949 run used for E1 (feeds.run_canon(1949, seed=1949)); A-WO2
    ledger: true         # apply sim/params/policy_ledger.yaml (A-LG1, A-LG2)
  ```
- `sim/kerala_sim/world/engines/econ.py`, in `_ensure_model` only: when `cfg.get("ledger", False)` is true, pass
  `ledger=ledger.load()` to `Model.new` (import `from ...econ import ledger`). Add `"A-LG1", "A-LG2"` to the
  `assumptions` list that `step` returns. Nothing else in the file changes.

### 6. `sim/tests/test_policy_ledger.py`
`CANON = paths.SIM / "runs" / "month-1949-s1949" / "budget_1125.json"` (read-only, utf-8). Use module-scoped fixtures
for the expensive runs (`run_canon` with and without the ledger, to 1949 and to 1950).
```python
def test_load():                     # 4 entries; ids PL-1949-01..04; kinds set_head, add_to_head, set_head, set_head
def test_load_rejects_bad_kind(tmp_path):   # a YAML with kind "bogus" -> ValueError
def test_load_rejects_duplicate_id(tmp_path):
def test_no_ledger_unchanged():      # run_canon(1949, seed=1949) and run_canon(1949, seed=1949, ledger=[]): budgets
                                     # identical; expenditure_total == canon expenditure_total - sum(adds_to_e1) within 1e-6
def test_1949_budget_parity():       # b = budget_document(run_canon(1949, seed=1949, ledger=load()), 1949):
                                     # set(b.expenditure) == set(canon["expenditure"]) and every head within 1e-6;
                                     # same for revenue and capital; the three totals within 1e-6
def test_notes():                    # model.ledger_notes[1949]: 4 items in file order; delta_lakh of PL-1949-01 equals
                                     # canon adds_to_e1["the Kerala Defence Force"] within 1e-6; PL-1949-02 == 9.0
def test_debt_carries():             # fs.debt[0] (1949, with ledger) - fs.debt[0] (without) == sum(adds_to_e1) / 100
                                     # within 1e-9 (crore)
def test_1950_carries_forward():     # run to 1950 with the ledger: the 1950 budget has "the Constituent Assembly",
                                     # "malaria control (new)" and the "(8 missions)" head; its defence head is > 290
                                     # and differs from the 1950 defence head without the ledger
def test_drop_head(tmp_path):        # a tmp ledger = the 4 entries + {id: X, year: 1950, kind: drop_head,
                                     # head: "the Constituent Assembly"}: the 1950 budget has no such head
def test_add_missing_head_raises():  # apply() with add_to_head on a head that is not in fs.spend -> ValueError
def test_world_econ_check():         # w = runner.make_world(seed=1950, only=["canon", "econ"]); runner.run(w, "1949-12",
                                     # "1950-01", canon_source=CanonSource()); check = w.state["econ"]["check"]:
                                     # check["econ_expenditure_total"] and check["econ_revenue_total"] equal canon
                                     # expenditure_total and revenue_total within 1e-6
```
If `only=["canon", "econ"]` fails because the econ engine needs another engine, use the smallest list that works and
say which in the report.

## Done when
- All new tests pass, and the full suite passes (157 + 11 = 168; report the number you see). `tests/test_econ_e1.py`
  and `tests/test_world_big.py` must pass unchanged.
- From `sim`: `..\.venv\Scripts\python.exe -m kerala_sim.world run 1947-08 1950-12 --seed 1950 --tag ledger-smoke --no-log`
  completes. In the report paste: the `econ.check` totals (econ vs canon, 1949), and the 1950 budget document's heads
  and totals (from the run folder's state, or from `econ.budget` in the January 1950 state). **This run is not
  canon**; do not write anything about it into `timeline/`, `wiki/` or `state/`.
- `git -C C:\Users\anant\kerala-agy\wt\T-0013 diff --stat main` lists only files in Scope (plus the report and this
  task file's status line).

## Checks to run (from `C:\Users\anant\kerala-agy\wt\T-0013\sim`)
- `..\.venv\Scripts\python.exe -m pytest tests\test_policy_ledger.py -q -p no:cacheprovider`
- `..\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`
- the smoke run above
- `git -C C:\Users\anant\kerala-agy\wt\T-0013 status --short`

## Context to read first (only these)
- `sim/periods/y1949_canon.py` lines 160-182 (read-only), `sim/periods/y1949.py` lines 45-60 (read-only)
- `sim/kerala_sim/econ/fiscal.py` (FiscalState, step, budget), `econ/pipeline.py` (Model, new, advance, run),
  `econ/feeds.py` (run_canon, budget_document)
- `sim/kerala_sim/world/engines/econ.py`, `sim/params/world_adapters.yaml`
- `sim/runs/month-1949-s1949/budget_1125.json`

## Review
Merged 2026-10-22 by Claude after fixes on the branch. Gemini's work was to spec, with exact 1949 parity: E1 plus the ledger
gives the approved ME 1125 budget head for head. Two 1950 tests failed. Gemini correctly diagnosed both, which lay outside its
Scope:
- E1 rescales consumption heads to production's consumption share, which is computed before the ledger, so the 1949
  additions were scaled away in 1950.
- The mission-head rename dropped the head from `non_consumption`.
Claude fixed both in `pipeline.py` (A-LG3). Drops now take effect before their year (A-LG4, `ledger.drop_before_year`),
because a mid-year drop broke E1's accounts identity. 11 tests; 182 pass on main after merging with T-0011. 1950 with the
ledger (not canon): revenue 2,378, spending 2,406 lakh (E1 alone 2,202); defence 297; debt Rs 6.3 crore against 2.6.
For the user later: the devaluation's revised revenue gain (Rs 109 lakh in the 1949 revised estimates) is not in the
ledger, because E1's customs model carries its own price effect from 1950. The Constituent Assembly head runs until a
drop entry is approved.
