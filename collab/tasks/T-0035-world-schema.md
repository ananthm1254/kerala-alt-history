status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-24 by Claude
phase: A-1 (sim/design/D8-build-phase-A.md)

# T-0035: World schema, array storage and crosswalks (deep simulation A-1)

## Read this first: how to work on this task
- **Follow this file literally.** Every file, class, function name, signature, YAML key and test name below is
  fixed. Do not rename, merge or "improve" them. If something is wrong or impossible, stop and write
  `BLOCKED: <reason>` as the first line of your report. Do not design around a problem.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0035`, branch `agy/T-0035`. **Never read, write, `cd`
  into or run anything inside `C:\Users\anant\OneDrive\...`.**
- **Python:** if `C:\Users\anant\kerala-agy\wt\T-0035\.venv\Scripts\python.exe` does not exist, use
  `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe` **only as the interpreter**,
  always with the working directory `C:\Users\anant\kerala-agy\wt\T-0035\sim`. Never `pip install`.
- **Before you start** run the full suite from `sim` (`python -m pytest -q`; it should say `336 passed`, about 4
  minutes) and write the number in the report.
- **Read-only:** `sim/runs/`, `state/`, `timeline/`, `sim/periods/`, the data CSVs, every file not in Scope.
- **Hard constraints:**
  - (a) No existing engine, indicator, event, draw or proposal changes. This task adds machinery only.
  - (b) A World saved before this task (a `world.json` with no `arrays.npz`) still loads exactly as today.
  - (c) Values that are not registered as `kind: array` in the schema are saved and loaded exactly as today (as JSON
    through `runlog._plain`), even if they are numpy arrays.
- Commit on your branch at the end with the message `T-0035: World schema, array storage, crosswalks`.

## Scope (the only files you may create or change)
- `sim/params/schema.yaml` (new)
- `sim/kerala_sim/world/schema.py` (new)
- `sim/kerala_sim/world/crosswalk.py` (new)
- `sim/kerala_sim/world/errors.py` (add one class)
- `sim/kerala_sim/world/state.py` (save and load of arrays only)
- `sim/kerala_sim/world/runner.py` (`make_world` only)
- `sim/tests/test_world_schema.py` (new)
- the task status line (set it to `done`) and `collab/reports/T-0035.md`

## Goal
The deep simulation (design: `sim/design/D1-schema.md`, approved by the user 2026-10-24) needs one registry of every
state path in the World:
- the dimensions and unit of each path, and its owner;
- how long other engines must lag their reads of it;
- whether approved canon constrains it.

It also needs numpy arrays stored in the World and saved compactly, and fixed crosswalks between the groupings the
existing engines use. This task builds those three pieces. No engine uses them yet.

## What to build

### 1. `sim/params/schema.yaml`
Exactly this structure: top-level keys `version`, `dims`, `units`, `fields`.
```yaml
version: 1
dims:                     # name: {size: int, labels: list of str | null}
  t: {size: 80, labels: null}          # taluk slots (crosswalk.taluk_slots); 76 used in 1947, 4 reserved
  a: {size: 101, labels: null}         # single years 0-99, 100+
  g: {size: 21, labels: null}          # 5-year age groups 0-4 ... 95-99, 100+
  s: {size: 2, labels: [female, male]}
  c: {size: 5, labels: [savarna, avarna, dalit, christian, muslim]}
  e: {size: 6, labels: [none, literate_no_school, primary, secondary, higher_secondary, degree]}
  k: {size: 9, labels: [owner, tenant, labourer, worker, middle, business, unemployed, student, not_in_lf]}
  m: {size: 3, labels: [never_married, married, widowed_separated]}
  q: {size: 5, labels: null}           # income quintiles
  o: {size: 5, labels: [travancore, cochin, malabar, canara, islands]}
  n: {size: 13, labels: [rice_food, plantations, coconut_coir, cashew, fisheries, forestry_mining, other_traditional,
                         modern_mfg, construction_utilities, trade_transport_tourism, finance_realestate,
                         public_admin_edu_health, it_business]}
units:                    # conversion factors: value_in_to = value_in_from * factor
  conversions:
    - {from: "Rs crore", to: "Rs lakh", factor: 100.0}
    - {from: "Rs lakh", to: "Rs crore", factor: 0.01}
    - {from: "thousand", to: "persons", factor: 1000.0}
    - {from: "persons", to: "thousand", factor: 0.001}
fields:                   # path: {kind, dims, unit, owner, lag, canon_anchor, description}
  ...
```
- **`fields`**: one entry for **every path in the `writes` tuple of every engine enabled in
  `sim/params/engines.yaml`** (today 19 engines, 43 paths; list them with the snippet in "Context"). Each entry is:
  `{kind: blob, dims: [], unit: mixed, owner: <engine key>, lag: 0, canon_anchor: false, description: "<one line
  from the engine's docstring or comments>"}`.
  - Keep the order of `engines.yaml`, then each engine's `writes` order.
- **Two example array fields**, appended after the blobs (used by the tests, owned by no running engine):
```yaml
  schema_demo.pop: {kind: array, dims: [t, a, s, c], unit: persons, owner: schema_demo, lag: 1, canon_anchor: true,
                    description: "test-only example of the cohort array (D1 section 2.1)"}
  schema_demo.capital: {kind: array, dims: [o, n], unit: "Rs crore", owner: schema_demo, lag: 1, canon_anchor: false,
                        description: "test-only example of a capital stock"}
```

### 2. `sim/kerala_sim/world/errors.py`
Add:
```python
class SchemaError(WorldError):
    """A path is not registered, or a value does not match its registered shape or unit."""
```

### 3. `sim/kerala_sim/world/schema.py`
```python
SCHEMA_PATH = paths.SIM / "params" / "schema.yaml"
KINDS = ("array", "blob")

@dataclass(frozen=True)
class Dim:
    name: str
    size: int
    labels: tuple | None

@dataclass(frozen=True)
class Field:
    path: str
    kind: str                 # "array" | "blob"
    dims: tuple               # dim names; () for blobs
    unit: str
    owner: str
    lag: int
    canon_anchor: bool
    description: str

class Schema:
    def __init__(self, dims: dict[str, Dim], fields: dict[str, Field], conversions: dict[tuple[str, str], float]): ...
    @classmethod
    def load(cls, path: Path | None = None) -> "Schema":
        """Read the YAML (default SCHEMA_PATH) and validate it. Raise SchemaError if:
        - a field's kind is not in KINDS;
        - an array field has an unknown dim, or a blob field has dims;
        - a field's owner is not the first part of its path;
        - a dim's labels are given and their count is not its size."""
    def field(self, path: str) -> Field:              # SchemaError (not KeyError) if not registered
    def has(self, path: str) -> bool
    def shape(self, path: str) -> tuple[int, ...]     # SchemaError for a blob
    def zeros(self, path: str) -> np.ndarray          # float64 zeros of shape(path)
    def labels(self, dim: str) -> tuple | None
    def validate_value(self, path: str, value) -> None:
        """Array field: value must be an np.ndarray, dtype float64, shape == shape(path); else SchemaError naming the
        path, expected and actual. Blob field: no check."""
    def array_paths(self) -> list[str]                # registered kind == "array", in file order
    def check_engines(self, engines) -> list[str]:
        """Return a list of problem strings (empty when fine):
        - '<engine>: write path <p> not in schema' for each unregistered write path;
        - '<p>: schema owner <o> but written by <engine>' when the owners disagree.
        Fields whose owner is not among the engines (e.g. schema_demo) are not problems."""
    def convert(self, value, from_unit: str, to_unit: str):
        """Same unit -> value unchanged. Else multiply by the registered factor (works for floats and arrays).
        SchemaError if no conversion is registered."""

def load(path: Path | None = None) -> Schema    # module-level cache keyed by the resolved path
```

### 4. `sim/kerala_sim/world/crosswalk.py`
```python
COMMUNITIES = ("savarna", "avarna", "dalit", "christian", "muslim")      # schema dim c
POLITICS_NAME = {"dalit": "bonded"}          # the politics and society engines' name for the same stratum
ECON_COMMUNITIES = ("Hindu", "Christian", "Muslim")
N_SLOTS = 80

def to_politics(name: str) -> str            # "dalit" -> "bonded"; others unchanged; ValueError if not in COMMUNITIES
def from_politics(name: str) -> str          # "bonded" -> "dalit"; others unchanged; ValueError if unknown
def to_econ3(x: np.ndarray, axis: int) -> np.ndarray:
    """Sum the c axis (size 5) into (Hindu, Christian, Muslim): Hindu = savarna + avarna + dalit. ValueError if
    x.shape[axis] != 5."""
def age_groups(x: np.ndarray, axis: int) -> np.ndarray:
    """Sum single years (axis size 101) into 21 groups: 0-4, 5-9, ..., 95-99, 100+. ValueError if size != 101."""
def taluk_slots(year: int) -> dict[int, int]:
    """taluk_id -> slot. Slots 0..75 are the rows of politics/geography.load_base() in file order (stable for every
    year). Taluk ids added by approved changes in geography.at(year) (taluk_new, taluk_split parts, taluk_merge,
    territory_add) take the next free slots 76..79 in change-log order. ValueError if more than N_SLOTS are needed.
    A taluk removed or merged away keeps its slot (inactive)."""
def active_slots(year: int) -> np.ndarray:   # bool array (N_SLOTS,): True where the slot's taluk_id is in geography.at(year).taluks
def slot_division(year: int) -> np.ndarray:
    """int array (N_SLOTS,): index into schema dim o's labels of each active slot's division (geography.at(year)),
    -1 for inactive slots."""
def taluks_to_divisions(x: np.ndarray, year: int, axis: int = 0) -> np.ndarray:
    """Sum the slot axis (size N_SLOTS) into the 5 divisions of dim o using slot_division(year); inactive slots are
    ignored. Result has size 5 on that axis."""
def spread_classes(k9: np.ndarray, axis: int = -1) -> np.ndarray:
    """Activity shares (size 9 on axis) -> the politics engine's 6 classes: the shares of unemployed, student and
    not_in_lf are spread over the first six in proportion to the first six's shares (A-SC2); if the first six sum to
    0, spread equally. Result sums to the input's sum along the axis."""
```
Use `kerala_sim.politics.geography` for the map (`load_base`, `at`, `load_changes`). Do not change geography.

### 5. `sim/kerala_sim/world/state.py` (save and load only)
- **`World.__init__`** takes an optional `schema: Schema | None = None` (keyword, default `None`) and stores
  `self.schema`.
- **`World.save(folder)`**, if `self.schema` is not `None`: for each path in `self.schema.array_paths()` whose value
  exists in `self.state` (or in `self.shadow`) and is an `np.ndarray`:
  - put the array into `folder / "arrays.npz"` (`np.savez_compressed`) under the key `"state:" + path` (or
    `"shadow:" + path`);
  - leave it out of `world.json`, replacing it with the string `"__array__"` at its place in the JSON.

  Everything else is unchanged: other numpy values still go through `_extract_plain` as today (hard constraint c).
- **`World.load(folder, engines, modes, schema=None)`**: after the existing restore, if `folder / "arrays.npz"`
  exists, put each array back at its path (`state` or `shadow` by the key prefix), as float64. If the file does
  not exist, do nothing new (hard constraint b).
- **Writes to array paths.** `World.put` is unchanged except that when `self.schema` is not `None` and
  `self.schema.has(path)` is true, it calls `self.schema.validate_value(path, value)` before writing.

### 6. `sim/kerala_sim/world/runner.py` (`make_world` only)
- `make_world` gains a keyword argument `schema_path: Path | None = None`.
- After sorting the engines, it does `sch = schema.load(schema_path)`, then
  `problems = sch.check_engines(sorted_engines)`. If `problems` is not empty it raises
  `SchemaError("; ".join(problems))`.
- It passes `schema=sch` to `World(...)`.

No other function changes.

### 7. `sim/tests/test_world_schema.py`
```python
def test_schema_loads_and_covers_engines():   # Schema.load(); check_engines(make_world-sorted engines) == []
def test_bad_schema_rejected(tmp_path):       # four small YAMLs, one per load() error rule, each raises SchemaError
def test_shape_zeros_validate():              # shape("schema_demo.pop") == (80,101,2,5); zeros dtype float64;
                                              # validate_value raises on wrong shape, wrong dtype (int), a list
def test_convert():                           # 3 Rs crore -> 300 Rs lakh; arrays too; unknown pair raises
def test_array_save_load_roundtrip(tmp_path): # a World with a fake engine owning schema_demo.* (writes
                                              # ("schema_demo.pop","schema_demo.capital")), random float64 arrays put,
                                              # saved, loaded: np.array_equal for both, dtype float64; world.json
                                              # holds "__array__" at those paths; arrays.npz exists
def test_old_world_loads(tmp_path):           # save a World with schema=None (no npz), load with a schema: state equal
def test_unregistered_numpy_unchanged(tmp_path): # a blob path holding an np.ndarray is saved as a JSON list as today
def test_crosswalk_communities():             # to_politics/from_politics round trip; to_econ3 on arange(5) -> [3,3,4]
def test_age_groups():                        # ones(101) -> 20 groups of 5 and one of 1; sums preserved
def test_taluk_slots_stable():                # taluk_slots(1947) == taluk_slots(2020) for the 76 base ids; values 0..75
def test_taluk_slots_with_change():           # changes=[a territory_add with taluk_id 999001, approved, year 1954]
                                              # via monkeypatching geography.load_changes: 1953 lacks it, 1954 maps
                                              # 999001 -> 76; active_slots(1954)[76] True
def test_taluks_to_divisions():               # ones over active 1947 slots sum to the count of taluks per division
def test_spread_classes():                    # [1,1,1,1,1,1,0.6,0,0] -> six values of 1.1; sums preserved
def test_make_world_rejects_unregistered(tmp_path): # a schema YAML missing one engine path -> SchemaError
```

## Done when
- All tests in `test_world_schema.py` pass.
- The full suite passes with **336 + the new tests**, and no existing test changed.
- `python -m kerala_sim.world list` prints the same order as before.
- The report lists the 43 registered blob paths and the time the suite took.

## Checks to run (from `sim`)
- `python -m pytest -q tests/test_world_schema.py`
- `python -m pytest -q` (full suite)
- `python -m kerala_sim.world list`

## Context to read first
- `sim/design/D1-schema.md` (the design; sections 2, 5, 6, 7)
- `sim/kerala_sim/world/state.py`, `runner.py` (`make_world`), `registry.py`, `errors.py`, `contract.py`
- `sim/kerala_sim/politics/geography.py` (`load_base`, `at`, `apply_change`, `load_changes`)
- To list the write paths:
```python
import yaml, importlib
for e in yaml.safe_load(open("params/engines.yaml")):
    if e.get("enabled", True):
        c = getattr(importlib.import_module(e["module"]), e["class"])
        print(e["key"], list(c.writes))
```

## Review
Merged 2026-10-24 by Claude. Diff read against the spec: schema, crosswalk, array save/load and the make_world check as
specified; arrays go to npz only when registered as kind array, so old worlds and blob numpy values are untouched.
Claude re-ran the full suite on the branch (350 passed) and `world list` (order unchanged). The settlement dim `u`
(D9) is not added: D9 is still a proposal.
