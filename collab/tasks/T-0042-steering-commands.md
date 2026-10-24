status: reviewed
runner: cli
model: gemini-3.8-flash-high   <!-- Sonnet only if Gemini fails review (agy usage limits, 2026-10-24) -->
created: 2026-10-24 by Claude
phase: A-6 (sim/design/D8-build-phase-A.md)
depends: T-0036 and T-0040 merged (both 2026-10-24); can run alongside T-0041 (no shared files). Finalised by Claude
against the merged code, 2026-10-24 (section "How the merged code does it today")

# T-0042: Steering files and the generic year commands (deep simulation A-6)

## Read this first
- The working rules of T-0035 apply.
- **Hard constraints:**
  - (a) `world run 1951` from `sim/steer/1951.yaml` reproduces `world-1951-03_1951-12-month-1951-s1951` exactly:
    the parity comparison of T-0036/T-0040 against a run written to a temporary runs folder.
  - (b) `world approve 1951` reproduces that run's `world_approved/` (the decisions `sim/periods/y1951_approve.py`
    applies). Revised by Claude, 2026-10-24, after the first worker found that a plain `World.load`/`World.save`
    round trip cannot be byte-equal to a folder written before later engines existed. Compare with a helper
    `same_world(a, b)` in the test:
    - **Files.** Every file in the approved folder exists in the new one. Extra files in the new one are allowed only
      under engines that the approved run's `world.json` `initialised` list lacks (today: `params/tree.json`), and
      they are listed in the report.
    - **`.json` files.** Equal after `json.load`. Then:
      - drop keys that the approved file lacks (today `world.json` `queue`, which must be empty `[]`);
      - compare the lists `initialised`, `imported` and `handed_over` as sets.
    - **`legislature/legislature_state.json`** must be equal with no exception: it is what the decisions change.
    - **`.csv` files.** Equal as tables: same columns and rows, numbers equal to 1e-12 relative.
    - **`.npz` arrays.** Equal.
    - Since 2026-10-24 `World.save` writes those three lists sorted (Claude's fix in `world/state.py`), so new folders
      are deterministic.
  - (c) Nothing under `sim/runs/` is overwritten. Commands write new run ids only, and the tests use `tmp_path` by
    pointing `paths.RUNS` at it.
- Commit message: `T-0042: steering files and kickoff/propose/run/approve/rollback`.

## Scope
- `sim/kerala_sim/world/steer.py` (new: the schema of `sim/design/D6-steering.md` §1, loader, validation)
- `sim/kerala_sim/world/ensemble.py` (new: multiprocess kickoff)
- `sim/kerala_sim/world/propose.py` (new: proposal sections 1, 3, 5 of D6 §3; sections 2, 4, 6 are stubs that say
  "after phase C")
- `sim/kerala_sim/world/__main__.py` (new subcommands beside the existing `list`, `run`, `rerun`, `diff`, `check`;
  the existing `run start end --seed` stays as it is; make `end` optional (`nargs="?"`), and `run <YYYY>` with no
  `end` is the steering run. Its seed is the steering file's `seeds.canon`.)
- `sim/kerala_sim/world/runner.py` (monthly snapshots; `run` accepts a steering object)
- `sim/kerala_sim/world/engines/politics.py` (read elections and autonomy from the steering object when given, else
  `world_adapters.yaml` as now)
- `sim/kerala_sim/world/engines/legislature.py` (add `apply_decision(world, decision)` only; see below)
- `sim/steer/1950.yaml`, `sim/steer/1951.yaml` (new: the approved settings, written from `timeline/1950/_year.md`,
  `timeline/1951/_year.md`, `world_adapters.yaml` and the y1951 scripts)
- `sim/steer/README.md` (new)
- ~~`sim/params/canon_runs.yaml` (rows for 1950 and 1951)~~ **Dropped (Claude, 2026-10-24).** Rows there make the
  World import 1950–51 as canon, and `tests/test_world_canon.py` asserts canon ends at 1949-12. That is a change of
  behaviour that belongs to a real `approve --write`, not to this task. Do not touch `canon_runs.yaml`;
  `approve --write` may write the row, but the tests never use `--write` against the real file.
- `sim/kerala_sim/world/rng.py` (added 2026-10-24: `Streams.to_plain()` / `Streams.from_plain(d)` saving each
  generator's `bit_generator.state`, so a snapshot restores the draws exactly; see "Rollback" below)
- `sim/kerala_sim/world/engines/negotiations.py` (added 2026-10-24: the pin hook only; see "Pins" below)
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

## How the merged code does it today (read before building)
- **The 1951 load** is `sim/periods/y1951.py` `load_world(seed)`:
  - `make_world(seed)`, then `World.load(BASE, engines, modes)` with `BASE` the 1950 run's `world/`;
  - set `engines` and `owner` from the fresh world, `seed`, `streams = Streams(seed)`, `halt = None`,
    `run_id = f"kickoff-1951-s{seed}"`;
  - `negotiations.drawn_years.discard("1951")`;
  - `development.revenue[1950] = 2657.0`.

  `steer.load_world(steer, seed)` must do exactly these steps, each driven by its key. The run command then sets
  `run_id = "world-run"` before `runner.run`, as `y1951_run.py` does.
- **The parity harness** is in `sim/tests/test_parity_1951.py` (`normalise`, `comparable` and the state check).
  Import those helpers in `test_world_steer.py`; do not copy or change them.
- **Posts.** Since 2026-10-24 each post in a month record carries an `engine` key, and a shadow engine's posts stay
  in its shadow record. `comparable()` drops `posts` when the approved run lacks them, so parity is unaffected.
- **Approving a decision.** There is no engine-level `apply_decision` yet. The function is
  `kerala_sim.legislature.constitution.apply_decision(leg, sh, when)`. `y1951_approve.py` calls it on the
  `Legislature` loaded from `world_approved/legislature/legislature_state.json`:
  - it collects the proposals of kind `constitution_question` or `constitution_adopt` from the 1950 and 1951 runs'
    `proposals.json`, sorted by `iso`;
  - for each one, `sh = dict(x["shock"], approved=True)` and `when = (year, month)` of `iso`;
  - for the `adopt` decision it adds `{"adopted": iso, "plebiscite": False, "commencement": "1951-09-25"}` to
    `sh["value"]`.

  Build it as follows:
  - Add `Legislature engine.apply_decision(world, decision)` to `world/engines/legislature.py`. It calls that
    function on `self.leg`, and changes nothing else (not `world.state`).
  - The 1951 steering file's `decisions` lists those proposals by `{target: legislature, run: <run id>, proposal:
    <proposal id>, approved: true, value: {...overrides}}`.
  - `approve` copies `world/` to `world_approved/`, `World.load`s it, applies the decisions in `iso` order, and
    `World.save`s it back.

  If the round trip through `World.load`/`save` alone changes any file's parsed content, write `BLOCKED:` with the
  file names. Do not hand-edit files to make them match.
- `sim/periods/y1950.py` is the 1950 equivalent (start from the 1947–49 canon run). `steer/1950.yaml` must load,
  but no 1950 parity test is required. The 1947–49 canon has no saved World folder, so 1950's `start_from` is
  `{canon_runs: "1947-08..1949-12"}`: the canon runs of `canon_runs.yaml`, imported as `y1950.py` does.
  `steer.load_world` raises `NotImplementedError` with that message for this form. Only `start_from: <run id>/world`
  (a saved World) must work in this task.

## Rollback and pins (added by Claude, 2026-10-24)
- **Rollback.** Monthly snapshots save the World (`World.save`) plus `streams.json` from `Streams.to_plain()`.
  Rollback restores both, so the re-run months draw exactly what the original drew until the directive changes
  something. `World.save` itself is unchanged.
- **Pins.** The negotiations engine gets `self.pins: dict[str, str]` (menu key to outcome), empty by default, and
  saved and loaded with its state. In `step`, after `draw_file`, a pinned menu's result keeps its draw (so the RNG
  stream is unchanged for every other menu) but its `outcome` is replaced by the pinned one, and `"pinned": True` is
  added to the draw record. An outcome that is not one of the menu's options raises `ValueError`.
  `steer.load_world` sets `pins` from the steering file's directives (`{pin: k7.<menu>, outcome: "..."}`, D6 §1).
  With no pins, nothing changes: parity must hold.

## Commands (`python -m kerala_sim.world …`)
| Command | Behaviour |
|---|---|
| `kickoff <year> [--mc N] [--end YYYY-MM] [--procs P]` | N seeds in P processes (default `os.cpu_count() - 1`), each from `steer.load_world`. Writes `runs/kickoff-<year>-s<seed>/` with `ensemble.csv` (seed × month × indicator), `decisions.json` (all draws with kind `negotiation`, `proposal`, or importance major+) and `alarms.json` (empty until envelopes exist) |
| `propose <year>` | Reads the kickoff; writes the "Year proposal (generated)" section into `timeline/<year>/_year.md` **only when `--write` is given**; otherwise prints it |
| `run <year>` | The canon seed; monthly snapshots in `<run>/snapshots/<YYYY-MM>/` (`World.save`); halts as today |
| `approve <year>` | Copies `world/` to `world_approved/`, applies the steering file's `decisions` through each engine's `apply_decision(world, decision)` (the legislature's, added above, is the first case; a decision that targets an engine without the method raises), sets `world_modes.yaml` and `canon_runs.yaml` rows **only when `--write` is given** |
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
- A 30-seed `kickoff 1951 --mc 30 --end 1951-12` (from the 1950 World, as the 1951 steering file says) runs in under
  3 minutes on this machine. Report the time; do not commit that run. (Revised 2026-10-24: there is no
  `steer/1952.yaml` yet, and writing it is canon work for the user.)

## Context
- `sim/design/D6-steering.md`, `D7-canon-conditioning.md` §1
- `sim/periods/y1951.py`, `y1951_run.py`, `y1951_approve.py`, `y1950.py`
- `sim/params/world_adapters.yaml`, `world_modes.yaml`, `canon_runs.yaml`
- `sim/kerala_sim/world/__main__.py`, `runner.py`, `diff.py`

## Review
**Claude, 2026-10-24: accepted.**
- **Workers.** agy hit its quota after 0.26 M tokens and left nothing. A Sonnet session blocked: its worktree was cut
  from a stale origin/main. A Haiku subagent did the task, in about 0.31 M tokens.
- **Haiku's two `BLOCKED` stops were both right, and both were Claude's spec errors:**
  - byte-equal approve parity, now the semantic `same_world`, with `World.save` sorting its set-derived lists;
  - 1950–51 canon rows, dropped.

  Claude added `rng.py` (exact stream state in snapshots) and a minimal negotiations pin hook to the scope.
- **Review.**
  - The engine changes are minimal.
  - Runs are never overwritten.
  - Rollback restores the random streams, and the test asserts that months 06–08 match.
  - Pinning already-pending results in `set_pins` is right for a rollback after the March draw.
  - 30-seed `kickoff 1951` took 9 s.
- **Claude's fixes at review:**
  - `politics.py` line endings restored (the worker had flipped all 814 lines; the real change is 14);
  - `sim/runs/*/snapshots/` is git-ignored (about 2 MB a month);
  - after merging main (T-0041's ledger engine adds `ledger/ledger.json`), `test_approve_1951_parity` pins only
    `params/tree.json` in the extras list, because `same_world` already enforces the rule.
- **Full suite** after the merge: 391 passed plus the fixed test.
- **Open, for later tasks:**
  - directive kinds other than `pin` are validated only;
  - autonomy `stop_at` and `list_from` are recorded only;
  - `propose` does not set `status: proposed`;
  - 1950's `start_from: {canon_runs}` raises `NotImplementedError`.
