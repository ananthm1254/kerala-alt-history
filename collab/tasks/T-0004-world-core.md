status: reviewed
runner: cli
model: gemini-3.8-flash-high   <!-- fallback claude-sonnet-4-6 if review rejects the first run -->
created: 2026-10-22 by Claude (rewritten 2026-10-22 with full skeletons and tests)

# T-0004: World core (state, engine contract, runner, modes)

## Read this first: how to work on this task
- **Follow this file literally.** It gives you the file names, the class and function names, their signatures and
  the tests. Do not rename anything, do not add features that are not asked for, do not redesign. If something here
  looks wrong or impossible, stop and write `BLOCKED: <reason>` as the first line of your report (AGENTS.md rule 6).
- **Where you are.** Your working directory is your own git worktree, `C:\Users\anant\kerala-agy\wt\T-0004`, on branch
  `agy/T-0004`. **Never read, write, `cd` into or run anything inside `C:\Users\anant\OneDrive\...`.** Everything you
  need is in your worktree.
- **Python.** Always use `C:\Users\anant\kerala-agy\wt\T-0004\.venv\Scripts\python.exe` (a link to the shared
  environment). Run tests from `C:\Users\anant\kerala-agy\wt\T-0004\sim`. **Never run `pip install`** or change the
  environment. Available packages: numpy, pandas, pyyaml, pytest (and what `requirements.txt` lists).
- **Before you start**, run the existing tests once and note the count (it should be `94 passed`):
  `cd C:\Users\anant\kerala-agy\wt\T-0004\sim; ..\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`
- **Do not touch any existing file.** You only create the files in Scope. In particular do not edit `kerala_sim/calendar.py`,
  `kerala_sim/runlog.py`, `kerala_sim/paths.py`, anything in `sim/runs/`, `state/`, `canon/`, `timeline/`.
- **Commit** on your branch at the end with the message `T-0004: world core` (one or more commits are fine).

## Goal
Build the package that will run every post-1947 engine month by month from one command, so any year can be run or
re-run (`sim/BUILD-PLAN.md` §1–2, phase P0). This task builds **only the core** and tests it with toy engines. Real
engines are wrapped later (T-0005 to T-0007).

## Scope (the only files you may create or change)
- `sim/kerala_sim/world/__init__.py`
- `sim/kerala_sim/world/errors.py`
- `sim/kerala_sim/world/contract.py`
- `sim/kerala_sim/world/state.py`
- `sim/kerala_sim/world/registry.py`
- `sim/kerala_sim/world/rng.py`
- `sim/kerala_sim/world/order.py`
- `sim/kerala_sim/world/modes.py`
- `sim/kerala_sim/world/runner.py`
- `sim/kerala_sim/world/__main__.py`
- `sim/kerala_sim/world/engines/__init__.py`
- `sim/kerala_sim/world/engines/toy.py`
- `sim/kerala_sim/world/README.md`
- `sim/params/engines.yaml`
- `sim/params/world_modes.yaml`
- `sim/tests/test_world.py`
- (plus `collab/tasks/T-0004-world-core.md` status line and `collab/reports/T-0004.md`)

## Background you need (short)
- The project already has a calendar: `kerala_sim.calendar.due(year, month)` returns a list of `Due` objects for that
  month. Each has `.item` (a dict from the YAML) and attribute access to its fields: `d.id`, `d.engine` (a string key
  such as `"money"`, `"opinion"`, `"legislation"`), `d.layer` (`"M"`, `"A"`, ...). Example for 1949-03: 31 items, e.g.
  `('money','money','M')`, `('approval','opinion','M')`, `('harvest-puncha','agriculture','A')`.
- The project already has a run logger: `kerala_sim.runlog.Run(engine, period, seed, inputs={}, shocks=[], tag="",
  overwrite=False, log=True, summary="")`. Used as `with Run(...) as run:`; it creates the folder
  `kerala_sim.runlog.RUNS / run.run_id` (run id = `f"{engine}-{period}[-{tag}]-s{seed}"`), writes `inputs.yaml`, and on
  exit writes `summary.md` and, if `log=True`, appends a row to `sim/runs/LOG.md`. `run.save_json(name, obj)` and
  `run.save_table(name, df)` write files into the folder. **In tests, monkeypatch `kerala_sim.runlog.RUNS` to
  `tmp_path` and always pass `log=False`**, so tests never write into `sim/runs/`.
- Month labels are strings `"YYYY-MM"`. The monthly simulation starts at `"1947-08"`.

## Files to write

### 1. `sim/kerala_sim/world/errors.py`
```python
"""Errors raised by the World core."""

class WorldError(Exception):
    """Base class."""

class OwnershipError(WorldError):
    """An engine wrote a path it does not own, or two engines claim the same path."""

class ShadowLeak(WorldError):
    """A non-shadow engine read a path owned by an engine running in shadow mode."""

class OrderError(WorldError):
    """The engines' read/write graph has a cycle."""

class ModeError(WorldError):
    """Bad mode, or import mode without a canon source."""
```

### 2. `sim/kerala_sim/world/contract.py`
Write exactly these names. Docstrings may be longer.
```python
from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path

LAYERS = frozenset({"M", "Q", "A", "S", "D", "T", "L"})
FIRST_LABEL = "1947-08"

def label(year: int, month: int) -> str:
    return f"{year}-{month:02d}"

def parse_label(s: str) -> tuple[int, int]:
    y, m = s.split("-"); return int(y), int(m)

def month_index(year: int, month: int) -> int:
    """Months since 1947-08 (1947-08 -> 0, 1948-01 -> 5)."""
    return (year - 1947) * 12 + (month - 8)

def labels(start: str, end: str) -> list[str]:
    """Inclusive list of month labels from start to end. Raise ValueError if end < start."""

@dataclass(frozen=True)
class Tick:
    year: int
    month: int
    @property
    def label(self) -> str: ...          # label(self.year, self.month)
    @property
    def index(self) -> int: ...          # month_index(...)
    @property
    def kickoff(self) -> bool: ...       # self.month == 1

@dataclass
class Result:
    events: list[dict] = field(default_factory=list)
    draws: list[dict] = field(default_factory=list)
    indicators: dict = field(default_factory=dict)
    proposals: list[dict] = field(default_factory=list)
    registry: list[dict] = field(default_factory=list)
    assumptions: list[str] = field(default_factory=list)

    def merge(self, other: "Result") -> None:
        """Extend the lists and update the indicators dict with other's (other wins on a key clash)."""

class BaseEngine:
    """Base class every engine subclasses. Subclasses set the class attributes and override step()."""
    key: str = ""
    cadence: frozenset = frozenset({"M"})
    calendar_keys: tuple = ()      # calendar `engine:` keys this engine answers; empty means (key,)
    reads: tuple = ()              # "engine.field" paths; a leading "~" means last month's value
    writes: tuple = ()             # paths it owns; each must start with f"{key}."
    after: tuple = ()              # engine keys that must run before this one

    def answers(self) -> tuple:
        return self.calendar_keys or (self.key,)

    def init(self, world, tick: Tick) -> None:
        """Create this engine's state at the first tick. Default: nothing."""

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        raise NotImplementedError(f"{self.key}: step")

    def load_canon(self, world, tick: Tick, canon) -> Result:
        raise NotImplementedError(f"{self.key}: no import mode")

    def handover(self, world, tick: Tick, canon) -> None:
        """Called once before the first native/shadow tick that follows an import tick. Default: nothing."""

    def save(self, folder: Path) -> None:
        """Save engine-held objects that are not plain JSON. Default: nothing."""

    def load(self, folder: Path) -> None:
        """Inverse of save. Default: nothing."""
```

### 3. `sim/kerala_sim/world/rng.py`
```python
import zlib
import numpy as np

def stream(seed: int, year: int, key: str) -> np.random.Generator:
    return np.random.default_rng(np.random.SeedSequence([int(seed), int(year), zlib.crc32(key.encode("utf-8"))]))

class Streams:
    """One generator per (engine key, year), created on first use and then reused (carried across months)."""
    def __init__(self, seed: int): self.seed = seed; self._g = {}
    def get(self, key: str, year: int) -> np.random.Generator:
        k = (key, year)
        if k not in self._g:
            self._g[k] = stream(self.seed, year, key)
        return self._g[k]
```

### 4. `sim/kerala_sim/world/state.py`
```python
class World:
    def __init__(self, seed: int, engines: list, modes, run_id: str = "", folder: Path | None = None): ...
        # attributes (all public):
        # self.seed, self.run_id, self.folder
        # self.engines: list[BaseEngine] in run order (set by runner after order.sort)
        # self.by_key: dict[str, BaseEngine]
        # self.modes: a modes.Modes object (see modes.py)
        # self.state: dict[str, dict]   -> {engine_key: {field: value}}
        # self.shadow: dict[str, dict]  -> same shape, for engines in shadow mode
        # self.lag: dict[str, object]   -> "engine.field" -> last month's value
        # self.history: dict[str, dict] -> month label -> month record (runner fills it)
        # self.ledger: list[dict]       -> named switches and overrides (runner and engines append)
        # self.tick: Tick | None        -> the current tick (runner sets it)
        # self.owner: dict[str, str]    -> path -> owning engine key (built from engines' writes)

    def mode_of(self, key: str, year: int) -> str: ...      # self.modes.resolve(key, year)

    def get(self, path: str, reader: str):
        """Read a path like "agriculture.food" or "agriculture.food.shortfall".
        - "~x.y" -> return self.lag["x.y"] (KeyError if missing).
        - Split on "."; the first part is the engine key, the rest are nested dict keys.
        - If the owning engine (first part) is in shadow mode this year and `reader` is NOT in shadow mode,
          raise ShadowLeak. A shadow reader reads shadow values first, then real state.
        - Missing path -> KeyError with the path in the message."""

    def put(self, path: str, value, writer: str) -> None:
        """Write a path. The path, or one of its parents, must be in the writer engine's `writes`; otherwise
        OwnershipError. If the writer is in shadow mode this year, write into self.shadow, else self.state.
        Create nested dicts as needed."""

    def snapshot_lag(self) -> None:
        """For every "~path" any engine reads, copy (copy.deepcopy) the current value into self.lag[path without ~],
        if the path exists; skip silently if it does not exist yet."""

    def save(self, folder: Path) -> None:
        """folder/world.json = {"seed","run_id","tick": label or None,"ledger","state": plain parts of self.state,
        "shadow": plain parts}; a value is "plain" if json.dumps succeeds on it after runlog._plain(); non-plain
        values are skipped here and each engine's own save(folder / key) is called."""

    @classmethod
    def load(cls, folder: Path, engines: list, modes) -> "World":
        """Inverse of save: rebuild a World with the given engines and modes, restore state/shadow/ledger/tick,
        then call engine.load(folder / key) for each engine."""
```
Put the plain-JSON helper in `state.py` as `def is_plain(v) -> bool`. Reuse `kerala_sim.runlog._plain` (import it).

### 5. `sim/kerala_sim/world/modes.py`
```python
VALID = ("import", "native", "shadow", "off")

def parse_years(s) -> tuple[int, int]:
    """"1947-1949" -> (1947, 1949); "1950-" -> (1950, 9999); "1951" or 1951 -> (1951, 1951)."""

class Modes:
    def __init__(self, rules: list[dict], default: str = "off"): ...
    @classmethod
    def from_yaml(cls, path: Path) -> "Modes": ...
    def resolve(self, key: str, year: int) -> str:
        """First rule whose years contain `year` and whose engines is "*" or a list containing `key` wins;
        else the default. Validate modes on construction (ModeError for an unknown mode)."""
    def with_override(self, keys: list[str], years: str, mode: str) -> "Modes":
        """Return a NEW Modes with {years, engines: keys, mode} inserted as the first rule (used by `rerun --shadow`)."""
```

### 6. `sim/params/world_modes.yaml`
```yaml
# Mode of each engine in each year (sim/BUILD-PLAN.md §1). First matching rule wins.
# years: "1947-1949" | "1950-" | "1951"; engines: a list of keys or "*"; mode: import | native | shadow | off
# T-0005 adds the import rows for approved years; T-0006/T-0007 add their engines to them.
rules:
  - {years: "1947-1949", engines: "*", mode: shadow}
  - {years: "1950-", engines: "*", mode: native}
default: "off"
```

### 7. `sim/kerala_sim/world/registry.py` and `sim/params/engines.yaml`
```python
def load_engines(path: Path, only: list[str] | None = None, include_disabled: bool = False) -> list[BaseEngine]:
    """Read the YAML list; import `module`, take attribute `class`, instantiate with no arguments.
    Skip entries with enabled: false unless include_disabled or the key is in `only`.
    If `only` is given, return only those keys (in file order). Then call check_ownership(engines)."""

def check_ownership(engines) -> dict[str, str]:
    """Return path -> engine key. Raise OwnershipError if a write path does not start with f"{key}." or if a path
    (or a parent/child of it) is claimed by two engines. Example: "a.x" and "b.x" are fine; "a.x" claimed by both
    engines "a" and "b" is impossible by the prefix rule, so the real check is the prefix rule plus duplicate keys."""
```
Also raise `WorldError` on duplicate engine keys.
`sim/params/engines.yaml`:
```yaml
# World engines (sim/BUILD-PLAN.md §2). One entry per engine; tasks add a line each.
# key: engine key; module: python module; class: class name; enabled: run by default
- {key: toyclock,  module: kerala_sim.world.engines.toy, class: ToyClock,  enabled: false}
- {key: toyreader, module: kerala_sim.world.engines.toy, class: ToyReader, enabled: false}
- {key: toyrandom, module: kerala_sim.world.engines.toy, class: ToyRandom, enabled: false}
- {key: toylag,    module: kerala_sim.world.engines.toy, class: ToyLag,    enabled: false}
- {key: toyannual, module: kerala_sim.world.engines.toy, class: ToyAnnual, enabled: false}
- {key: toycanon,  module: kerala_sim.world.engines.toy, class: ToyCanon,  enabled: false}
```

### 8. `sim/kerala_sim/world/order.py`
```python
def sort(engines: list[BaseEngine]) -> list[BaseEngine]:
    """Topological order. Edge A -> B if B reads (no "~") a path whose engine key (first part) is A, or B.after
    contains A. Reads of keys not among the engines are ignored. Kahn's algorithm; when several engines are ready,
    take them in their input order (stable). On a cycle raise OrderError listing the engines left, with the hint
    'use a "~" lagged read to break the cycle'."""
```

### 9. `sim/kerala_sim/world/engines/toy.py` (test engines; copy exactly)
```python
from ..contract import BaseEngine, Result

class ToyClock(BaseEngine):
    key = "toyclock"; writes = ("toyclock.n",)
    def init(self, world, tick): world.put("toyclock.n", 0, self.key)
    def step(self, world, tick, due, rng):
        n = world.get("toyclock.n", self.key) + 1
        world.put("toyclock.n", n, self.key)
        return Result(indicators={"toy_n": n})

class ToyReader(BaseEngine):
    key = "toyreader"; reads = ("toyclock.n",); writes = ("toyreader.double",)
    def step(self, world, tick, due, rng):
        v = 2 * world.get("toyclock.n", self.key)
        world.put("toyreader.double", v, self.key)
        return Result(indicators={"toy_double": v})

class ToyRandom(BaseEngine):
    key = "toyrandom"; writes = ("toyrandom.u",)
    def step(self, world, tick, due, rng):
        u = float(rng.random())
        world.put("toyrandom.u", u, self.key)
        return Result(draws=[{"kind": "toy", "draw": u}], indicators={"toy_u": u})

class ToyLag(BaseEngine):
    key = "toylag"; reads = ("~toyreader.double",); writes = ("toylag.prev",)
    def step(self, world, tick, due, rng):
        try:
            v = world.get("~toyreader.double", self.key)
        except KeyError:
            v = None
        world.put("toylag.prev", v, self.key)
        return Result(indicators={"toy_prev": v})

class ToyAnnual(BaseEngine):
    key = "toyannual"; cadence = frozenset({"A"}); writes = ("toyannual.years",)
    def init(self, world, tick): world.put("toyannual.years", [], self.key)
    def step(self, world, tick, due, rng):
        ys = world.get("toyannual.years", self.key) + [tick.year]
        world.put("toyannual.years", ys, self.key)
        return Result(events=[{"y": tick.year, "m": tick.month, "day": 1, "section": "economy",
                               "marker": "(S)", "text": "toy annual", "importance": "low"}])

class ToyCanon(BaseEngine):
    key = "toycanon"; writes = ("toycanon.v",)
    handovers = 0
    def step(self, world, tick, due, rng):
        world.put("toycanon.v", "native", self.key); return Result(indicators={"toy_canon": "native"})
    def load_canon(self, world, tick, canon):
        v = canon.month(tick.label)["v"]
        world.put("toycanon.v", v, self.key); return Result(indicators={"toy_canon": v})
    def handover(self, world, tick, canon):
        type(self).handovers += 1
```

### 10. `sim/kerala_sim/world/runner.py`
```python
CADENCE_STEPS = {"M": "every month", "A": "January only", "Q": "Mar/Jun/Sep/Dec", "S/D/T/L": "when due"}

def should_step(engine, tick, due_for_engine) -> bool:
    """True if "M" in cadence; or "A" in cadence and tick.kickoff; or "Q" in cadence and tick.month in (3,6,9,12);
    or any of S, D, T, L in cadence and due_for_engine is non-empty."""

def make_world(seed, engines_path=None, modes_path=None, only=None, modes=None, run_id="") -> World:
    """Load engines (registry.load_engines; default path = paths.SIM / "params" / "engines.yaml"), sort them
    (order.sort), load modes (default paths.SIM / "params" / "world_modes.yaml") unless `modes` is given, build
    World, set world.engines to the sorted list, world.owner from check_ownership."""

def step_month(world, tick, canon_source=None, dues=None) -> dict:
    """One month. Steps, in this order:
    1. world.tick = tick; world.snapshot_lag()
    2. dues = calendar.due(tick.year, tick.month) if dues is None; group by d.engine
    3. for each engine in world.engines:
         mode = world.mode_of(engine.key, tick.year)
         if mode == "off": record mode, continue
         if engine.key not in world._initialised: engine.init(world, tick); add it
         rng = world.streams.get(engine.key, tick.year)
         due_e = [d for d in dues if d.engine in engine.answers()]
         if mode == "import":
             if canon_source is None: raise ModeError
             res = engine.load_canon(world, tick, canon_source); world._imported.add(engine.key)
         else:  # native or shadow
             if engine.key in world._imported and engine.key not in world._handed_over:
                 engine.handover(world, tick, canon_source); world._handed_over.add(engine.key)
             res = engine.step(world, tick, due_e, rng) if should_step(engine, tick, due_e) else Result()
         put res into the record: shadow engines -> record["shadow"][key] = asdict(res);
         others -> extend record lists / update indicators; record["by_engine"][key] =
         {"mode": mode, "stepped": bool, "assumptions": res.assumptions, "due": [d.id for d in due_e]}
    4. record["indicators"] = {"period": tick.label, **indicators}  (period first)
    5. world.history[tick.label] = record; return record
    Record keys, always present: events, draws, indicators, proposals, registry, by_engine, shadow."""

def run(world, start: str, end: str, canon_source=None, calendar_fn=None) -> World:
    """For each label in contract.labels(start, end): step_month(world, Tick(y, m), canon_source,
    dues=calendar_fn(y, m) if calendar_fn else None). Return world. (calendar_fn lets tests avoid the real calendar.)"""

def write_run(world, period: str, tag: str = "", log: bool = True, summary: str = "") -> Path:
    """with runlog.Run(engine="world", period=period, seed=world.seed, tag=tag, log=log, overwrite=True,
                     inputs={"engines": [e.key for e in world.engines], "modes": <rules list>}, summary=summary) as r:
        r.save_json("months", {label: rec without "shadow"})
        r.save_table("indicators", DataFrame([rec["indicators"] for rec in history.values()]))
        r.save_json("proposals", [p for rec in history.values() for p in rec["proposals"]])
        for each shadow engine key: write r.dir/"shadow"/key/"months.json" = {label: rec["shadow"][key]}
        world.save(r.dir / "world")
    world.run_id = r.run_id; return r.dir"""
```
`World` needs three private sets the runner uses: `_initialised`, `_imported`, `_handed_over`, and
`self.streams = rng.Streams(seed)`. Add them in `World.__init__`.

### 11. `sim/kerala_sim/world/__main__.py`
Use `argparse` with subcommands. Make `sim/` importable the same way other CLIs here do (look at
`kerala_sim/politics/__main__.py` and copy its approach). Run as `python -m kerala_sim.world ...` from `sim/`.
```
list                                   print each engine: key, cadence, answers(), writes, then the run order
run START END --seed N [--tag T] [--engines a,b] [--from RUN_ID] [--no-log]
rerun YEAR --shadow a,b [--seed N] [--tag T] [--no-log]
```
- `run`: make_world (only=engines if given; with no engines given, all enabled engines); if `--from`, load the
  saved World from `kerala_sim.runlog.RUNS / RUN_ID / "world"`; runner.run; write_run(period=f"{START}..{END}").
- `rerun YEAR`: modes = Modes.from_yaml(...).with_override(shadow keys, str(YEAR), "shadow"); run Jan–Dec of YEAR
  with tag `shadow` + given tag. (Canon import comes in T-0005; until then rerun only works for engines that do not
  need it: that is fine.)
- With no enabled engines, `list` prints "no enabled engines" and exits 0.

### 12. `sim/kerala_sim/world/README.md`
One page: what the World is; the four modes; how to add an engine (subclass BaseEngine, set key/cadence/reads/
writes, add a line to `params/engines.yaml`); lagged reads; the run folder layout; the CLI. Plain short sentences.

## Tests: `sim/tests/test_world.py`
Write these tests (names exactly). Use a helper that builds a World from toy classes directly (not from YAML) with an
explicit `Modes`, and a `calendar_fn=lambda y, m: []` so the real calendar is not needed, except where noted.
```python
def make(engines, rules=None, default="native", seed=1): ...   # helper: World with order.sort(engines)

def test_labels_and_tick():            # labels("1947-11","1948-02") == 4 labels; Tick(1948,1).kickoff; index 5
def test_order_reads_and_after():      # [ToyReader(), ToyClock()] sorts to clock, reader
def test_order_cycle():                # two ad-hoc engines reading each other -> OrderError
def test_lagged_read_breaks_cycle():   # ToyLag reads ~toyreader.double: no edge; month 2 toy_prev == month 1 toy_double
def test_ownership_refused():          # an engine putting "toyclock.n" from key "toyreader" -> OwnershipError
def test_bad_write_prefix():           # check_ownership on an engine with writes=("other.x",) -> OwnershipError
def test_shadow_isolation():           # ToyClock in shadow, ToyReader native -> ShadowLeak on step;
                                       # with both shadow -> fine and world.state has no "toyclock" values
def test_shadow_results_separate():    # shadow engine's indicators appear under record["shadow"][key], not top level
def test_rng_independent_of_engine_set():  # ToyRandom's draws for 3 months equal with and without ToyClock added
def test_rng_carried_and_reproducible():   # month 1 and 2 draws differ; a second identical run gives the same draws
def test_rng_new_year_new_stream():    # draws for Jan 1949 equal stream(seed,1949,"toyrandom").random() first value
def test_annual_only_january():        # run 1948-11..1949-02: toyannual.years == [1949]
def test_import_then_handover():       # Modes: toycanon import in 1948, native from 1949; canon stub with
                                       # month(label) -> {"v": label}; run 1948-11..1949-02:
                                       # indicators toy_canon == "1948-11","1948-12","native","native";
                                       # ToyCanon.handovers == 1 (reset it to 0 at test start)
def test_import_without_source():      # import mode, canon_source None -> ModeError
def test_off_mode_skips():             # default "off": no indicators except "period"
def test_modes_parse_and_override():   # parse_years cases; resolve order; with_override puts the new rule first
def test_save_load_roundtrip(tmp_path):# run 3 months with ToyClock+ToyReader, save, load, state equal, then 1 more
                                       # month on the loaded world gives toy_n == 4
def test_write_run_folder(tmp_path, monkeypatch):  # monkeypatch kerala_sim.runlog.RUNS to tmp_path; write_run(log=False);
                                       # months.json, indicators.csv (first column "period"), proposals.json,
                                       # summary.md, world/world.json exist; with a shadow engine,
                                       # shadow/<key>/months.json exists
def test_registry_yaml_loads():        # load_engines(params/engines.yaml, include_disabled=True) gives 6 toy engines
def test_due_routing():                # an engine with calendar_keys=("opinion",) and cadence {"L"} gets the Due
                                       # items whose engine is "opinion" and steps only when it has some
                                       # (build fake Due objects with kerala_sim.calendar.Due(item={...}))
```
Every test must be independent and must not write outside `tmp_path`.

## Done when
- All the tests above exist and pass, and the existing suite still passes: the total is the old count + the new tests.
- `python -m kerala_sim.world list` prints "no enabled engines" (toys are disabled) and exits 0.
- `collab/reports/T-0004.md` follows the AGENTS.md template and lists: the files created, the exact test output
  line (e.g. `115 passed in 20s`), and anything in this spec you had to interpret.
- Nothing outside Scope changed: `git status` in your worktree shows only Scope files before your commit.

## Checks to run (from `C:\Users\anant\kerala-agy\wt\T-0004\sim`)
- `..\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`
- `..\.venv\Scripts\python.exe -m kerala_sim.world list`
- `git -C C:\Users\anant\kerala-agy\wt\T-0004 status --short`

## Context to read first (only these)
- `sim/BUILD-PLAN.md` §1–2
- `sim/kerala_sim/calendar.py` lines 1–62 and the function `due`
- `sim/kerala_sim/runlog.py`
- `sim/kerala_sim/paths.py`
- `sim/kerala_sim/politics/__main__.py` (only how it sets up imports and argparse)
- `sim/tests/conftest.py`

## Review
Merged 2026-10-22 by Claude. Followed the spec; 114 tests pass (94 + 20), re-run by Claude in the worktree; scope
clean; main tree untouched during the run. Notes for later tasks: `World.history` is not saved in `world/`
(run folders hold `months.json`, so `--from` resumes without history: fine); `write_run` uses `overwrite=True`
(only `world-*` ids, no clash with canon runs).
