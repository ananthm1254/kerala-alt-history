status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-24 by Claude
phase: A-2 (sim/design/D8-build-phase-A.md)
depends: T-0035 merged (Claude re-reads this spec against the merged code before dispatch)

# T-0036: The param tree (rules as code) and the 1951 parity test (deep simulation A-2)

## Read this first: how to work on this task
- **Follow this file literally.** Names, signatures, YAML keys and test names are fixed. If something is wrong or
  impossible, stop and write `BLOCKED: <reason>` as the first line of your report.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0036`, branch `agy/T-0036`. **Never read, write, `cd`
  into or run anything inside `C:\Users\anant\OneDrive\...`.** Python as in T-0035 (interpreter only, working
  directory `...\wt\T-0036\sim`, never `pip install`).
- **Before you start**:
  1. Run the full suite and write the count in the report.
  2. Write and run `tests/test_parity_1951.py` (section 5) **before any other change**. If it fails on the untouched
     branch, stop with `BLOCKED: parity fails before the change` and paste the first difference.
- **Read-only:** `sim/runs/`, `state/`, `timeline/`, `sim/periods/` (importing from it is allowed), data CSVs, every
  file not in Scope.
- **Hard constraint:** every World indicator, event, draw and proposal is identical before and after this task.
  The parity test proves it.
- Commit message: `T-0036: param tree, hazard facts and adapter constants as params; 1951 parity test`.

## Scope (the only files you may create or change)
- `sim/kerala_sim/world/params_tree.py` (new)
- `sim/kerala_sim/world/engines/params.py` (new)
- `sim/kerala_sim/world/errors.py` (add one class)
- `sim/kerala_sim/world/state.py` (add `World.param` only)
- `sim/kerala_sim/world/kits/hazard.py` (`load_catalogue` only)
- `sim/kerala_sim/world/engines/politics.py` (the three adapter constants only)
- `sim/params/hazards.yaml` (remove the `facts:` block, add one key)
- `sim/params/engines.yaml` (one line)
- `sim/params/world_modes.yaml` (add `params` to the import row)
- `sim/params/schema.yaml` (one field)
- `sim/policy/params/hazard_facts.yaml` (new)
- `sim/policy/params/adapters.yaml` (new)
- `sim/policy/README.md` (new, 20 lines at most)
- `sim/tests/test_params_tree.py` (new)
- `sim/tests/test_parity_1951.py` (new)
- `sim/tests/fixtures/hazard_facts_before.yaml` (new)
- the task status line and `collab/reports/T-0036.md`

## Goal
**Why.** The design (`sim/design/D5-decisions.md` §2) keeps every rule that a policy, an Act or a decision can change
as a **dated value** with the reason it changed. This is "rules as code". Today such values sit in two places:
- the dated `facts` in `sim/params/hazards.yaml`;
- the constants in `sim/params/world_adapters.yaml`.

**What this task does.** It builds the tree, moves those two sets into it with identical values, and adds the parity
test that every later phase-A task must pass.

## What to build
### 1. `sim/kerala_sim/world/errors.py`
Add `class ParamError(WorldError): """A param path is unknown, or a change would rewrite its history."""`

### 2. `sim/kerala_sim/world/params_tree.py`
```python
PARAMS_DIR = paths.SIM / "policy" / "params"

@dataclass
class Change:
    start: str          # "YYYY-MM" (YAML key `from`)
    value: object
    by: str             # who set it: "canon:<id>", "k7:<menu>", "act:<id>", "directive:<id>", "budget:<year>"

@dataclass
class Param:
    path: str
    unit: str
    default: object
    changes: list       # list[Change], kept sorted by start
    note: str = ""

class ParamTree:
    def __init__(self, params: dict[str, Param]): ...
    @classmethod
    def load(cls, folder: Path | None = None) -> "ParamTree":
        """Read every *.yaml in folder (default PARAMS_DIR), sorted by file name. Each file maps path ->
        {unit, default, changes: [{from, value, by}], note}. ParamError on a duplicate path across files, a missing
        `by` on a change, or a `from` that is not YYYY-MM."""
    def has(self, path: str) -> bool
    def value(self, path: str, label: str):
        """The value of the latest change with start <= label (string comparison), else the default.
        ParamError if unknown."""
    def subtree(self, prefix: str, label: str) -> dict:
        """{path[len(prefix):]: value(path, label)} for every path starting with prefix, in sorted order."""
    def set(self, path: str, start: str, value, by: str) -> None:
        """Append a change. ParamError if path unknown, or if start < the start of the latest existing change
        (history is never rewritten). An equal start replaces nothing: it is added after (the later one wins)."""
    def as_fact_specs(self, prefix: str) -> dict:
        """The old hazards.yaml `facts` format: {name: {"default": d, "changes": [{"from": s, "value": v}, ...]}} for
        every path under prefix (name = path without prefix); `by` is dropped. Lets kits.hazard keep its API."""
    def to_plain(self) -> dict          # JSON-safe, round-trips through from_plain
    @classmethod
    def from_plain(cls, d: dict) -> "ParamTree"
```

### 3. `sim/kerala_sim/world/engines/params.py`
```python
class ParamsEngine(BaseEngine):
    key = "params"
    cadence = frozenset({"M"})
    writes = ("params.tree",)
    def __init__(self): self.tree = ParamTree.load()
    def init(self, world, tick): world.put("params.tree", self.tree.to_plain(), self.key)
    def step(self, world, tick, due, rng): world.put("params.tree", self.tree.to_plain(), self.key); return Result()
    def load_canon(self, world, tick, canon): same as step
    def save(self, folder): write folder/"tree.json" (to_plain)
    def load(self, folder): if folder/"tree.json" exists, self.tree = ParamTree.from_plain(...)  (else keep the loaded files)
```
- It draws no random numbers.
- `engines.yaml`: add `- {key: params, module: kerala_sim.world.engines.params, class: ParamsEngine, enabled: true}`
  as the **second** line (after `canon`).
- `world_modes.yaml`: add `params` to the 1947–1949 import list.
- `schema.yaml`: register `params.tree` as a blob owned by `params`.

### 4. `World.param` (`world/state.py`)
```python
def param(self, path: str, label: str | None = None):
    """Value of a param at `label` (default: the current tick's label) from the params engine's tree.
    ParamError if there is no params engine or the path is unknown."""
```
It reads `self.by_key["params"].tree` directly. It is a read of rules, not of another engine's state, and creates
no ordering edge.

### 5. The move (values must be identical)
- **`sim/policy/params/hazard_facts.yaml`**: every fact in the `facts:` block of `sim/params/hazards.yaml`, as
  `hazard.fact.<name>`, with:
  - `unit` (`bool` or `mult`);
  - the same `default`;
  - each change with the same `from` and `value`;
  - `by` from the comment on that line (for example `k7-1949:cpk_switch` for `cpk_parl`,
    `canon:1950-part2-H2b` for `h2_drive`, `canon:C4-1949` for the RSS ban). Write `by: "canon:hazards.yaml"` where
    the comment names no source.
- **`sim/params/hazards.yaml`**: delete the `facts:` block. Add the top-level key `facts_from: "hazard.fact."` with
  the comment `# dated facts live in sim/policy/params/hazard_facts.yaml (T-0036)`.
- **`kits/hazard.py` `load_catalogue(path=None, tree=None)`**: if the YAML has `facts_from`, then
  `facts = (tree or ParamTree.load()).as_fact_specs(data["facts_from"])`; else the old `facts` block, so old test
  fixtures still work. Everything else is unchanged.
- **`sim/policy/params/adapters.yaml`**: `adapter.politics.union` (0.37, `by: "canon:A-L2"`),
  `adapter.politics.lang_status` (0.7, `by: "canon:1947-49"`), `adapter.politics.food_premium_weight` (0.5,
  `by: "canon:A-WO3"`), each with an empty `changes` list.
- **`world/engines/politics.py`**: read those three with `world.param("adapter.politics.<name>")` instead of
  `cfg.get(...)`. Leave everything else that reads `world_adapters.yaml` (elections, autonomous) unchanged. Do not
  edit `world_adapters.yaml` (its three values stay there, unused, until A-6).
- **`sim/policy/README.md`**: what the folder is (the catalogue in a later task, `params/` now), the file format,
  and the rule that a change needs `by`.

### 6. `sim/tests/test_parity_1951.py` (the parity test for every phase-A task)
```python
APPROVED = RUNS / "world-1951-03_1951-12-month-1951-s1951"

def replay_1951():
    """Load the World exactly as sim/periods/y1951_run.py does (import y1951 from sim/periods via sys.path; call
    K.load_world(1951); set w.run_id = "world-run"; runner.run(w, "1951-03", "1951-12", canon_source=CanonSource())).
    Return w.history. Never call write_run (it writes into sim/runs)."""

def normalise(history, run_id):
    """Apply write_run's two in-memory rewrites (events with run_id "world-run" get run_id and marker
    f"(S: {run_id})"; proposals' run_id likewise), drop each record's "shadow" key, then return
    json.loads(json.dumps(runlog._plain(...)))."""

def comparable(months: dict, approved: dict) -> dict:
    """Engines added after the approved run (here `params`) add rows to each record's "by_engine". Drop every
    by_engine key that is not in the approved record of the same month; everything else is compared whole."""

def test_parity_1951_months():      # comparable(normalise(replay_1951(), APPROVED.name), approved) == approved,
                                    # approved = json.load(APPROVED/"months.json")
def test_parity_1951_indicators():  # the indicators rows equal APPROVED/indicators.csv (pandas, check_exact=True)
```
- Mark both tests `@pytest.mark.parity`, and register the marker in `conftest.py` only if it already registers
  markers (otherwise leave the decorator off).
- If the comparison fails, print the first differing month and key.
- The test must not write anything under `sim/runs/`.

### 7. `sim/tests/test_params_tree.py`
```python
def test_load_all():                  # ParamTree.load() reads both files; 3 adapter params; every hazard fact present
def test_value_by_date():             # hazard.fact.cpk_parl False at 1949-03, True at 1949-04
def test_set_appends_and_refuses_rewrite()   # set at 1952-01 ok; then at 1951-06 raises ParamError
def test_fact_specs_equal_old():      # as_fact_specs("hazard.fact.") == the old facts block, which you copy
                                      # unchanged into sim/tests/fixtures/hazard_facts_before.yaml before deleting it
def test_world_param():               # make_world: world.param("adapter.politics.union", "1950-01") == 0.37
def test_roundtrip():                 # from_plain(to_plain()) equal; ParamsEngine save/load
```

## Done when
- Both parity tests pass before and after the change.
- The full suite passes with the new tests, and no existing test changed (fixture-based hazard tests still pass
  through the old `facts` branch).
- `python -m kerala_sim.world list` shows `params` second.

## Checks to run (from `sim`)
- `python -m pytest -q tests/test_parity_1951.py tests/test_params_tree.py`
- `python -m pytest -q`

## Context to read first
- `sim/design/D5-decisions.md` §2, `sim/design/D8-build-phase-A.md` (parity P)
- `sim/params/hazards.yaml` (header and `facts`), `sim/kerala_sim/world/kits/hazard.py`, `world/engines/hazards.py`
- `sim/kerala_sim/world/engines/politics.py` (`_load_adapters`, `step`)
- `sim/periods/y1951.py` (`load_world`), `sim/periods/y1951_run.py`, `sim/kerala_sim/world/runner.py` (`write_run`)

## Review
Merged 2026-10-24 by Claude. Diff read: the param tree, the params engine, `World.param`, hazard facts moved with
identical values (the old block kept as a test fixture), the three adapter constants read through the tree. The
parity test is a real replay of 1951-03..12 from the saved 1950 World. Claude re-ran the full suite on the merged
tree (358 passed) and the parity tests (2 passed), and mutation-checked parity: union 0.37 -> 0.38 is NOT caught
(indicators are rounded, approval to 0.1 point), union 0.95 with food weight 4.0 is caught. Follow-up added to
T-0040: also compare the unrounded end-of-run World state. schema.yaml conflict (line endings) resolved by Claude,
with the D9/D10 dims kept. Usage 0.56 M tokens, 1,114 s.
