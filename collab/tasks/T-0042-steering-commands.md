status: open
runner: cli
model: gemini-3.8-flash-high   <!-- Sonnet only if Gemini fails review (agy usage limits, 2026-10-24) -->
created: 2026-10-24 by Claude
phase: A-6 (sim/design/D8-build-phase-A.md)
depends: T-0036 and T-0040 merged; can run alongside T-0041 (no shared files). **Claude finalises this spec against
the merged code before dispatch**

# T-0042: Steering files and the generic year commands (deep simulation A-6)

## Read this first
- The working rules of T-0035 apply.
- **Hard constraints:**
  - (a) `world run 1951` from `sim/steer/1951.yaml` reproduces `world-1951-03_1951-12-month-1951-s1951` exactly:
    the parity comparison of T-0036/T-0040 against a run written to a temporary runs folder.
  - (b) `world approve 1951` reproduces that run's `world_approved/` exactly (the decisions `sim/periods/y1951_approve.py`
    applies), compared file by file.
  - (c) Nothing under `sim/runs/` is overwritten. Commands write new run ids only, and the tests use `tmp_path` by
    pointing `paths.RUNS` at it.
- Commit message: `T-0042: steering files and kickoff/propose/run/approve/rollback`.

## Scope
- `sim/kerala_sim/world/steer.py` (new: the schema of `sim/design/D6-steering.md` §1, loader, validation)
- `sim/kerala_sim/world/ensemble.py` (new: multiprocess kickoff)
- `sim/kerala_sim/world/propose.py` (new: proposal sections 1, 3, 5 of D6 §3; sections 2, 4, 6 are stubs that say
  "after phase C")
- `sim/kerala_sim/world/__main__.py` (new subcommands)
- `sim/kerala_sim/world/runner.py` (monthly snapshots; `run` accepts a steering object)
- `sim/kerala_sim/world/engines/politics.py` (read elections and autonomy from the steering object when given, else
  `world_adapters.yaml` as now)
- `sim/steer/1950.yaml`, `sim/steer/1951.yaml` (new: the approved settings, written from `timeline/1950/_year.md`,
  `timeline/1951/_year.md`, `world_adapters.yaml` and the y1951 scripts)
- `sim/steer/README.md` (new)
- `sim/params/canon_runs.yaml` (rows for 1950 and 1951)
- `sim/tests/test_world_steer.py` (new)
- the task status line and `collab/reports/T-0042.md`

## Goal
**Replace the per-year scripts** (`sim/periods/y1951*.py`) with one steering file per year and the commands in D6
§2. The scripts stay where they are. Claude archives them after review.

**The `--from` loader.** The kickoff-only adjustments of A-51q (reseeding, clearing the election halt, the
negotiations mark, the development revenue base) become generic steps in `steer.load_world(steer)`, each driven by
a key in the steering file:
- `start_from`;
- `reseed: true`;
- `clear_halt: true`;
- `redraw_menus: ["1951"]`;
- `engine_state: {development: {revenue: {1950: 2657.0}}}`.

## Commands (`python -m kerala_sim.world …`)
| Command | Behaviour |
|---|---|
| `kickoff <year> [--mc N] [--end YYYY-MM] [--procs P]` | N seeds in P processes (default `os.cpu_count() - 1`), each from `steer.load_world`. Writes `runs/kickoff-<year>-s<seed>/` with `ensemble.csv` (seed × month × indicator), `decisions.json` (all draws with kind `negotiation`, `proposal`, or importance major+) and `alarms.json` (empty until envelopes exist) |
| `propose <year>` | Reads the kickoff; writes the "Year proposal (generated)" section into `timeline/<year>/_year.md` **only when `--write` is given**; otherwise prints it |
| `run <year>` | The canon seed; monthly snapshots in `<run>/snapshots/<YYYY-MM>/` (`World.save`); halts as today |
| `approve <year>` | Copies `world/` to `world_approved/`, applies the steering file's `decisions` through each engine's `apply_decision(world, decision)` (the legislature's existing constitution `apply_decision` is the first case; other engines without the method raise when a decision targets them), sets `world_modes.yaml` and `canon_runs.yaml` rows **only when `--write` is given** |
| `rollback <YYYY-MM> --run <run_id> --with <directive-id>` | Loads the snapshot of the month before, adds the directive from the year's steering file, re-runs to the year's end, and writes a new run id plus a `world diff` against the original |

## Tests: `sim/tests/test_world_steer.py`
```python
def test_steer_schema():            # 1950.yaml and 1951.yaml load; bad keys raise
def test_run_1951_parity():         # constraint (a)
def test_approve_1951_parity():     # constraint (b)
def test_kickoff_small():           # --mc 2 --end 1951-06 from the 1950 World in tmp; ensemble.csv has 2 seeds
def test_snapshots_and_rollback():  # run 1951 to 1951-08 with snapshots; rollback at 1951-06 with a pin directive on
                                    # a 1951 menu: months before 1951-06 identical, the pinned outcome present
```

## Done when
- The tests pass, the full suite passes, and the parity tests pass.
- A 30-seed `kickoff 1952 --end 1952-12` runs in under 3 minutes on this machine. Report the time; do not commit
  that run.

## Context
- `sim/design/D6-steering.md`, `D7-canon-conditioning.md` §1
- `sim/periods/y1951.py`, `y1951_run.py`, `y1951_approve.py`, `y1950.py`
- `sim/params/world_adapters.yaml`, `world_modes.yaml`, `canon_runs.yaml`
- `sim/kerala_sim/world/__main__.py`, `runner.py`, `diff.py`

## Review
<!-- Claude fills this in -->
