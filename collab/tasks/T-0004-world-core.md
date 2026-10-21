status: open
runner: cli
model: gemini-3.8-flash-high   <!-- fallback claude-sonnet-4-6 if review rejects the first run -->
created: 2026-10-22 by Claude

# T-0004: World core (state, engine contract, runner, modes)

## Goal
Build the package that runs every post-1947 engine month by month from one command, so any year can be run or re-run
(`sim/BUILD-PLAN.md` §1–2, phase P0). This task builds only the core and tests it with toy engines. It does **not**
wrap any existing engine (T-0005 to T-0007 do that) and must not change any existing file outside Scope.

## Scope (the only files you may create or change)
- `sim/kerala_sim/world/__init__.py`
- `sim/kerala_sim/world/state.py`
- `sim/kerala_sim/world/contract.py`
- `sim/kerala_sim/world/registry.py`
- `sim/kerala_sim/world/rng.py`
- `sim/kerala_sim/world/order.py`
- `sim/kerala_sim/world/runner.py`
- `sim/kerala_sim/world/__main__.py`
- `sim/kerala_sim/world/engines/__init__.py`
- `sim/kerala_sim/world/engines/toy.py` (test engines only)
- `sim/params/engines.yaml`
- `sim/params/world_modes.yaml`
- `sim/tests/test_world.py`
- `sim/kerala_sim/world/README.md`

## Spec
### contract.py
```python
from typing import Protocol
@dataclass(frozen=True)
class Tick:
    year: int; month: int
    index: int            # months since 1947-08 (1947-08 -> 0)
    kickoff: bool         # month == 1 (annual engines run here; MONTHLY.md §1)
    label: str            # "1949-03"

@dataclass
class Result:
    events: list[dict] = field(default_factory=list)       # keys: y, m, day, section, marker, text, importance (+ any)
    draws: list[dict] = field(default_factory=list)
    indicators: dict = field(default_factory=dict)
    proposals: list[dict] = field(default_factory=list)
    registry: list[dict] = field(default_factory=list)
    assumptions: list[str] = field(default_factory=list)

class Engine(Protocol):
    key: str
    cadence: frozenset[str]           # subset of {"M","Q","A","S","D","T","L"}
    reads: tuple[str, ...]            # "engine.field" paths; a leading "~" means last month's value (no order edge)
    writes: tuple[str, ...]           # paths this engine owns; must start with f"{key}."
    after: tuple[str, ...]            # engine keys that must run first
    def init(self, world, tick) -> None
    def step(self, world, tick, due: list, rng) -> Result
    # optional, used in import mode and at the import -> native boundary:
    def load_canon(self, world, tick, canon) -> Result      # set own state from the canon month; default: raise NotImplementedError
    def handover(self, world, tick, canon) -> None          # rebuild full state from canon before the first native month
    def save(self, folder: Path) -> None ; @classmethod load(cls, folder: Path)
```
Provide a `BaseEngine` with sensible defaults (empty reads/after, `cadence={"M"}`, no-op init/save, `step` raising).
`due` is the list of `kerala_sim.calendar.Due` items for this tick whose `engine` equals the engine's key.

### state.py
`World` holds: `seed`, `run_id`, `folder`, `state: dict[str, dict]` (namespaced by engine key), `shadow: dict[str, dict]`,
`lag: dict[str, Any]`, `modes` (resolved per engine per year), `ledger: list[dict]` (named switches and overrides),
`history: dict[str, dict]` (label → month record, see runner), `engines` (ordered).
- `world.get(path, reader_key)`: resolves `"a.b.c"`; raises `ShadowLeak` if a non-shadow engine reads a path owned by an
  engine that is in shadow mode this year; "~path" returns `world.lag[path]`.
- `world.put(path, value, writer_key)`: refuses a path not in that engine's `writes` (`OwnershipError`); a shadow
  engine's writes go to `world.shadow`, others to `world.state`.
- `save(folder)` / `World.load(folder)`: JSON for plain state, each engine's own `save`/`load` for its objects,
  `world.json` with seed, clock, modes, ledger. Round trip must be exact for plain state.

### rng.py
`stream(seed: int, year: int, key: str) -> np.random.Generator` using
`np.random.SeedSequence([seed, year, zlib.crc32(key.encode())])`. The runner keeps one generator per (key, year) and
carries it across months. Adding or removing an engine must not change any other engine's draws (test it).

### registry.py and `sim/params/engines.yaml`
YAML list of `{key, module, class, enabled}`; `load_engines(path)` imports and instantiates. Refuse two engines that own
the same path, or a write path not prefixed by the engine's key. Ship the file with the toy engines only, disabled by
default (`enabled: false`); tests load them explicitly.

### order.py
Topological order: edge A → B when B reads (without "~") a path A writes, or B lists A in `after`. Ties keep
`engines.yaml` order. A cycle raises `OrderError` naming the engines and suggesting a "~" lagged read.

### `sim/params/world_modes.yaml` and mode resolution
```yaml
# first matching rule wins; years "1947-1949", "1950-" or "1951"; engines a list or "*"
rules:
  - {years: "1947-1949", engines: "*", mode: shadow}
  - {years: "1950-", engines: "*", mode: native}
default: off
```
Modes: `import` (call `load_canon`; skip `step`), `native` (call `step`), `shadow` (call `step`, writes go to shadow),
`off` (skip). At the first native tick after an import tick, call `handover` once. Ship exactly the two rules above;
T-0005 adds import rows.

### runner.py
`run(world, start: str, end: str, canon_source=None)` steps month labels inclusive. For each tick:
1. snapshot lagged paths into `world.lag`;
2. compute `calendar.due(year, month)` once and group by engine key;
3. for each engine in order: resolve mode, get rng, call the method for the mode, collect its `Result`;
4. build the month record `{"events": [...], "draws": [...], "indicators": {...}, "proposals": [...],
   "registry": [...], "by_engine": {key: {"mode": m, "assumptions": [...]}}}`, where shadow engines' results go
   under `record["shadow"][key]` instead of the top-level lists;
5. `world.history[label] = record`.
`canon_source` is an object with `month(label) -> object` (T-0005 provides the real one); `import` mode with no
`canon_source` raises.
At the end write the run folder through `kerala_sim.runlog.Run(engine="world", period=..., seed=..., tag=...)`:
`months.json` (history without shadow parts), `indicators.csv` (one row per month, `period` first),
`proposals.json`, `shadow/<key>/months.json`, `world/` (saved World). Do not touch `state/` or `sim/runs/LOG.md`
except through `Run`'s own logging, and pass `log=False` in tests.

### __main__.py (CLI)
```
python -m kerala_sim.world list                     # engines, cadence, owner paths, resolved order
python -m kerala_sim.world run 1950-01 1950-12 --seed 1950 [--tag t] [--from <run_id>] [--engines a,b]
python -m kerala_sim.world rerun 1949 --shadow health,census [--seed 1949]
```
`rerun` sets the named engines to shadow for that year and others per `world_modes.yaml`. `--from` loads the saved
World from a run folder.

### Toy engines (engines/toy.py) for the tests
`ToyClock` (writes `toyclock.n`, increments monthly), `ToyReader` (reads `toyclock.n`, writes `toyreader.double`),
`ToyRandom` (writes `toyrandom.u`, one uniform a month), `ToyLag` (reads `~toyreader.double`), `ToyAnnual`
(cadence A, steps only when `tick.kickoff`), and a canon stub for import mode.

## Steps
1. Read the Context files. 2. Write the modules to the spec. 3. Write the tests. 4. Write `world/README.md` (how to
add an engine, modes, the CLI). 5. Run the checks; commit on your branch.

## Done when
- Tests cover: topological order and cycle error; lagged read; ownership refusal; shadow isolation (`ShadowLeak`);
  rng independence when an engine is added; carried generator gives different draws in different months and the
  same draws on a re-run; annual engines step only in January; import mode calls `load_canon`; `handover` called once
  at the boundary; save/load round trip; a run folder with all files written (to a tmp dir; never write into
  `sim/runs/` from tests: make the runs root injectable).
- The existing suite still passes.

## Checks to run
- From `sim/`: `..\.venv\Scripts\python.exe -m pytest tests -q` (all pass)
- `..\.venv\Scripts\python.exe -m kerala_sim.world list` runs (may list no engines)

## Context to read first
- `sim/BUILD-PLAN.md` §1–2
- `sim/MONTHLY.md` §1–2
- `sim/kerala_sim/calendar.py` (`Due`, `due`)
- `sim/kerala_sim/runlog.py` (`Run`)
- `sim/kerala_sim/paths.py`
- The shape of a canon month record: `sim/runs/month-1947-1948-s1948/months.json` (read one month only)

## Review
<!-- Claude fills this in -->
