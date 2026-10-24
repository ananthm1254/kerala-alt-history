status: reviewed
runner: cli
model: gemini-3.8-flash-high   <!-- Sonnet only if Gemini fails review (agy usage limits, 2026-10-24) -->
created: 2026-10-24 by Claude
phase: A-3 (sim/design/D8-build-phase-A.md)
depends: T-0035 and T-0036 merged (both merged 2026-10-24; spec re-checked against the merged code the same day)

# T-0040: Contract v2: phases, events, handlers, posts, fixed-point blocks (deep simulation A-3)

## Read this first: how to work on this task
- **Follow this file literally.** Names, signatures, YAML keys and test names are fixed. If something is wrong or
  impossible, write `BLOCKED: <reason>` as the first line of your report.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0040`, branch `agy/T-0040`. **Never touch
  `C:\Users\anant\OneDrive\...`.** Python as in T-0035.
- **Before you start**: run the full suite and `tests/test_parity_1951.py`; write both results in the report.
- **Hard constraints:**
  - (a) Parity: `tests/test_parity_1951.py` passes after the change, and so does the import rerun of 1947-08..1949-12
    (`tests/test_world_canon.py`).
  - (b) The run order becomes the phase order of section 2. Every engine still runs after every engine it reads
    unlagged, so values must not change. Parity is checked order-insensitively inside each month (section 5).
  - (c) No existing engine draws a different random number. New streams are separate keys.
  - (d) An engine that sets none of the new attributes runs exactly as before.
- Commit message: `T-0040: contract v2 (phases, events, handlers, posts, fixed point)`.

## Scope (the only files you may create or change)
- `sim/kerala_sim/world/contract.py`
- `sim/kerala_sim/world/runner.py`
- `sim/kerala_sim/world/order.py`
- `sim/kerala_sim/world/registry.py` (read the `phase` column)
- `sim/kerala_sim/world/events.py` (new)
- `sim/kerala_sim/world/errors.py` (add classes)
- `sim/params/events.yaml` (new)
- `sim/params/engines.yaml` (add a `phase:` key to every line)
- `sim/tests/test_world_contract_v2.py` (new)
- `sim/tests/test_parity_1951.py` (only `comparable()`, section 5)
- the task status line and `collab/reports/T-0040.md`

## Goal
This task builds the machinery of `sim/design/D3-coupling.md`:
- each month runs in eight ordered **phases**;
- engines exchange typed **events**, which other engines turn into effects through **impact handlers**;
- engines return **ledger posts** (applied in T-0041);
- a phase can solve a **fixed-point block**.

No existing engine gets a handler in this task. The machinery is tested with toy engines.

## What to build
### 1. `contract.py`
- `PHASES = ("exo", "decide", "physical", "market", "public", "social", "opinion", "close")`
- `BaseEngine` gains these class attributes, with these defaults:
  - `phase: str = ""` (empty means "as listed in engines.yaml");
  - `handles: tuple = ()`;
  - `posts: tuple = ()`;
  - `params: tuple = ()`;
  - `iterate: bool = False`.
- It also gains two methods:
  - `def handle(self, world, tick, event: dict, rng) -> Result: raise NotImplementedError`;
  - `def solve(self, world, tick, it: int) -> float: raise NotImplementedError`.
- `Result` gains `posts: list = field(default_factory=list)` and `merge` extends it.

### 2. `engines.yaml` and `registry.py`
- Every engine line gains `phase: <one of PHASES>`, exactly:

  | Phase | Engines (in this YAML order inside the phase) |
  |---|---|
  | `exo` | canon, params, drivers, climate, festivals |
  | `decide` | negotiations, effects |
  | `physical` | population, society, agriculture |
  | `market` | money, commodities |
  | `public` | development, econ |
  | `social` | hazards, sport, people, flows |
  | `opinion` | politics, legislature |
  | `close` | none yet |

  The resulting run order is canon, params, drivers, climate, festivals, negotiations, effects, population, society,
  agriculture, money, commodities, development, econ, hazards, sport, people, flows, politics, legislature.
  `legislature` sits in `opinion` for now because it reads `politics.approval` in the same month (Claude moves it in
  phase B). Every cross-phase read in this table is forward. If you find a backward one, stop:
  `BLOCKED: backward read <engine> <path>`.
- `registry.load_engines` sets `engine.phase` from the YAML `phase` key when the class leaves it empty. A YAML line
  with no `phase` key (the disabled toy engines) leaves it empty. `WorldError` if a given value is not in PHASES.
  Checked against the merged code (2026-10-24): `params` is the second line of `engines.yaml`, and inside every
  phase the table's order is already the YAML order.

### 3. `order.py`
`sort(engines)`:
1. Group by `PHASES.index(e.phase)`.
2. Inside a group, sort topologically as today.
3. An unlagged read of a path whose owner is in a **later** phase raises `OrderError` ("lag it with ~").
4. Engines with an empty phase, which only happens in tests that build engines directly, are treated as one group
   after all the others, sorted as today.

### 4. `events.py` and `sim/params/events.yaml`
**`events.yaml`** holds the kinds listed in `sim/design/D3-coupling.md` §4.2 (the table's nine groups). Each kind has:
```yaml
strike: {group: economy, section: economy, importance: medium, size_keys: [persons, days], needs_actors: false}
```
Choose `section`, `importance` and `size_keys` by the design table and common sense, and list your choices in the
report. Claude reviews them.

**`events.py`**:
```python
REQUIRED = ("id", "kind", "date", "source")
def load_taxonomy(path=None) -> dict
def make_event(kind: str, source: str, tick, day: int = 1, **fields) -> dict:
    """A new event dict with id f"ev-{tick.label}-{source}-{n:04d}" (n counts per source per month, kept in a
    module-level counter reset by reset_counters(label)), date {"y","m","day"}, taxonomy defaults for section and
    importance unless given, and every other field passed through. EventError if kind is unknown or a size key in
    the taxonomy is missing from fields.get("size", {})."""
def reset_counters(label: str) -> None
```
**Existing events keep their current shape.** Engines that emit plain dicts today are not changed, and their events
are not validated. Only events created with `make_event` (they carry `kind`) are dispatched.

### 5. `runner.step_month`: dispatch, posts and fixed point
**Engines run phase by phase, as now.** After each engine's step, every event in `res.events` that has a `kind` in
the taxonomy is offered to handlers:
- **Same month**: to every engine in a **later phase** whose `handles` contains the kind. The handler is called
  right before that engine's own step in the same month.
- **Next month**: to engines in the **same or an earlier phase**. The event goes into `world.queue`, and is handled
  next month right before the handler's own step.
- **Calls**: `res2 = engine.handle(world, tick, event, rng_h)` with `rng_h = world.streams.get(engine.key +
  ":handle", tick.year)`. Its Result is merged into the record like a step's.

**Order of handling inside an engine**: queued events first (in the order queued), then same-month events (in
emission order). The queue is saved and loaded with the World (`world.json`, key `queue`; absent means empty).

**Posts.**
- Each `res.posts` entry must have `kind`, `frm`, `to`, `amount_lakh`, and its `kind` must be in the engine's
  `posts` (prefix match: `"tax:"` allows `"tax:sales"`). Otherwise `PostError`.
- Valid posts are appended to `record["posts"]` (a new list key, always present). They are applied in T-0041.

**Fixed point.**
- After all non-iterating engines of a phase have stepped, the phase's engines with `iterate = True` are swept with
  `solve(world, tick, it)`, in order, for `it = 0, 1, …`, until the largest returned change is below 1e-6 or 12
  sweeps.
- The runner itself does no damping; damping is the engine's job, inside `solve`.
- Non-convergence adds a draw record `{"kind": "nonconvergence", "phase": p, "sweeps": 12, "max_change": x}`.

**Two more rules.**
- `decide`-phase engines get an extra stream, `world.streams.get(engine.key + ":decide", tick.year)`, through a new
  `world.rng_decide(engine_key)` helper. They are not given it by default.
- **Record keys.** The record gains `posts` and `handled` (a list of `{"event": id, "engine": key}`). Old keys are
  unchanged. Parity compares old keys only: extend T-0036's `comparable()` to drop `posts` and `handled` when the
  approved record lacks them, and compare `events`, `draws`, `proposals` and `registry` of each month as
  multisets: sort each list by `json.dumps(item, sort_keys=True)` on both sides before comparing. The run order
  changes the order in which engines append, not what they append.

### 6. Stronger parity (review finding on T-0036)
`tests/test_parity_1951.py` compares indicators, which are rounded, so a small change can pass unseen (union share
0.37 -> 0.38 did). Add `test_parity_1951_state()`: after the replay, `json.loads(json.dumps(runlog._plain(...)))` of
`world.state` for the engines of the approved run must equal `state` in the approved run's `world/world.json`, key
by key, with floats compared exactly. Keys of engines added after the approved run are dropped, as in
`comparable()`. If the approved `world.json` lacks a key the replay has, list it in the report instead of failing.

## Tests: `sim/tests/test_world_contract_v2.py` (toy engines only)
```python
def test_phase_order():                  # toy engines in mixed YAML order come out grouped by phase
def test_backward_read_refused():        # an unlagged read of a later phase raises OrderError; with ~ it is fine
def test_event_same_month_later_phase()  # emitted in physical, handled by a social engine in the same month
def test_event_next_month_earlier_phase()# emitted in social, handled by a decide engine next month; queue saved/loaded
def test_handler_stream_separate():      # adding a handler leaves the emitting and handling engines' step draws equal
def test_posts_checked():                # a post of an undeclared kind raises PostError; a declared one is recorded
def test_fixed_point_converges():        # two iterate engines solving x = 0.5 y + 1, y = 0.5 x + 1 reach 2.0
def test_nonconvergence_logged():        # a solve that always returns 1.0 logs one nonconvergence draw
def test_make_event_validates():         # unknown kind, missing size key -> EventError
def test_old_engines_unchanged():        # an engine with no new attributes runs as before (record equal)
```
Add `PostError` and `EventError` to `errors.py`.

## Done when
- The new tests pass; the full suite passes; both parity tests pass.
- `world list` prints the run order of section 2.

## Context to read first
- `sim/design/D3-coupling.md` (all of it)
- `sim/kerala_sim/world/runner.py`, `order.py`, `contract.py`, `registry.py`, `state.py`, `rng.py`
- `sim/tests/test_world.py` (the toy-engine test style)

## Review
Merged 2026-10-24 by Claude. Diff read: phases, ordering, the event taxonomy (65 kinds), dispatch and queue,
posts checking, the fixed-point loop and the stronger parity test, as specified. Claude's fix at merge: the worker
had added the event queue and `rng_decide` by monkeypatching `World.__init__`, `save` and `load` from runner.py
(state.py was outside its Scope); they now live in `World` itself. Checks: 369 tests pass on the merged tree; the
three parity tests pass; run order as specified; the small mutation (union 0.37 -> 0.38) that T-0036's parity
missed is now caught by the state test. Usage 0.45 M tokens, 1,227 s.
