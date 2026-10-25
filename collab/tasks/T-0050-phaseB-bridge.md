status: reviewed
runner: Haiku subagent (agy weekly quota out until about 2026-10-28)
model: gemini-3.8-flash-high
created: 2026-10-25 by Claude
phase: B, wave 1 (B-0 in `sim/design/D11-build-phase-B.md`)
depends: gate A (T-0049); runs alongside T-0052 (disjoint Scope)

# T-0050: Event bus and bridge, conditioning flag, v2 switch, P′ test and the 1952 reference

## Read this first
- The working rules of T-0035 apply: follow the spec literally, work only in the worktree, use the interpreter,
  write `BLOCKED:` when stuck. Commit after each numbered item.
- Read `sim/design/D11-build-phase-B.md` §2 first: rules R1–R8. This task builds the tools those rules need.
- **Hard constraint: no canon-facing number, event, draw or proposal changes.**
  - `tests/test_parity_1951.py` and `tests/test_phaseA_1949_51.py` must pass.
  - So must the new P′ test (item 5).
- No engine is changed except `hazards` (item 2, bus events only). This task builds the plumbing; phase B engines use
  it later.
- Last commit message: `T-0050: event bus and bridge, conditioning flag, v2 switch, P' test, 1952 reference`.

## Why
- No engine has a `handles` list yet. The runner dispatches only events whose `kind` is in `params/events.yaml`, and
  the hazard events carry `hazard` and `outcome` but no `kind`. So no handler can see a strike, an epidemic or a
  riot.
- Adding taxonomy fields to the existing event dicts would change the recorded events and break parity. They also
  feed the month pages. So typed events travel on a separate **bus**: dispatched to handlers and logged, but never
  put in the narrative `events` list.

## Scope
- `sim/kerala_sim/world/contract.py`
- `sim/kerala_sim/world/runner.py`
- `sim/kerala_sim/world/modes.py`
- `sim/kerala_sim/world/state.py`
- `sim/kerala_sim/world/bridge.py` (new)
- `sim/kerala_sim/world/engines/hazards.py`
- `sim/kerala_sim/world/__main__.py`
- `sim/params/event_map.yaml` (new)
- `sim/params/engine_versions.yaml` (new)
- `sim/params/world_modes.yaml` (comment lines only: document the `condition` key)
- `sim/tests/test_parity_1951.py` (`comparable` only)
- `sim/tests/test_bridge.py` (new)
- `sim/tests/test_canon_parity_B.py` (new)
- `sim/tests/fixtures/canon_parity_B_known_diffs.json` (new)
- `sim/runs/_ref/phaseB-1952/` (new, written by item 6; add `sim/runs/_ref/README.md` saying it is not canon)
- `sim/ENGINES.md` (the bus and the v2 switch, one paragraph each)
- the task status line and `collab/reports/T-0050.md`

## Items
1. **The bus.**
   - `Result` gets a field `bus: list[dict]` (default empty).
   - The runner validates each bus item:
     - it must have been made with `world.events.make_event`;
     - its kind must be in the taxonomy;
     - its required size keys must be present (the value may be `None` when the source does not know it; the map in
       item 2 says which).
   - Dispatch follows D3 §4.3:
     - to the `handles` of engines in later phases the same month;
     - to engines in the same or earlier phases next month, from the queue.
     This is the existing dispatch, applied to bus items.
   - The month record gets a key `"bus"` (a list of the items) only when non-empty.
   - Bus items are never added to `events`.
   - In `tests/test_parity_1951.py::comparable`, drop `"bus"` when the approved record lacks it, as is already done
     for `posts` and `handled`.
   - Tests (`test_bridge.py`):
     - a toy engine in `social` emits a bus `strike`;
     - a toy handler in `opinion` sees it the same month;
     - a handler in `physical` sees it next month;
     - the record's `events` is unchanged;
     - adding the handler shifts no other engine's draw.
2. **The bridge for hazards** (`bridge.py`, `params/event_map.yaml`).
   - `event_map.yaml` maps each hazard key in `params/hazards.yaml` to a taxonomy kind and its size keys, as fields
     of the outcome dict. For example:

     | Hazard | Kind | Size keys | Also |
     |---|---|---|---|
     | `strike` | `strike` | `persons ← workers`, `days ← days` | `sector` kept as a field |
     | `epidemic` | `epidemic_outbreak` | `deaths ← deaths`, `cases ← null` | `disease`, `division` |
     | `communal_minor`, `communal_deadly`, `land_clash` | `riot` | | |
     | `firing` | `police_firing` | | |

     The worker reads every hazard key in the catalogue and maps each one. A key with no fitting kind is listed in
     the report, not forced into one.
   - `bridge.hazard_bus(outcomes, tick, source="hazards")` returns the bus items.
   - The hazards engine calls it:
     - in `step`, on `out["outcomes"]`;
     - in `load_canon`, on the outcomes of the canon month record. In import months the canon's own fired hazards
       thereby reach the bus. This is the **canon event feed** of D7 §3.2.
   - Nothing else in hazards changes.
   - Tests:
     - every hazard key maps or is listed as unmapped;
     - a 1949 import month with a canon strike puts one `strike` item on the bus with its persons and days;
     - the 1951-03..05 replay's bus items equal the hazard outcomes one for one.
3. **The conditioning flag.**
   - A mode rule may carry `condition: true`.
   - `Modes.resolve` keeps returning the mode string. A new `Modes.conditioned(key, year) -> bool` and
     `World.conditioned(key, year)` say whether the matching rule had the flag.
   - Document the key in the comment block of `world_modes.yaml`. Add no rows in this task.
   - Test: a rule with the flag gives `conditioned` true for its years, false elsewhere.
4. **The v2 switch, shadow twins and handover.**
   - `params/engine_versions.yaml` lists `{engine: {v2_from: "1952-01"}}`. It is empty in this task, with a comment.
   - `World.v2(key, label) -> bool` is true from that month on.
   - **The twin contract** (D11 R2). A twin is an engine with key `<key>_v2`, mode `shadow` in 1949–51. At the main
     engine's first v2 month, the runner calls `main.handover_from_twin(world, twin)` once, before the main engine's
     step. The default implementation copies `twin.export_state()` into `main.import_v2_state(state)`.
   - A twin's rows in `world_modes.yaml` are `shadow` with `condition: true` for 1949–1951 and an explicit `off` from
     1952. Both rows sit above the `1950-` `"*"` native row, which would otherwise make the twin native. The test's
     toy rows show the pattern.
   - Test: a toy main engine and twin, where the twin counts months from 1949-01 in shadow. At 1952-01 the main
     engine continues the twin's count, and canon-facing output before 1952 is unchanged.
5. **The P′ test** (`test_canon_parity_B.py`).
   - Run a fresh 1947-08..1951-02, seed 1950, with canon imports, as T-0049 Part 2 does (reuse
     `backtests/bt_phaseA_1949_51.py` functions; do not copy them).
   - Compare with `world-1947-08_1951-02-month-1950-s1950` through `normalise` and `comparable`.
   - Allow only the differences listed in `fixtures/canon_parity_B_known_diffs.json`:
     - the 1951-01 draw `wb_sengulam_month`;
     - the 10 legislature indicators and 15 events of 1951-02, from T-0049 summary item 2.
     Write the fixture from an actual run of the merged main, not by hand, and state in it why each difference is
     allowed.
   - The test fails on any other difference and prints it.
   - Mark it `@pytest.mark.slow` if the suite has the marker; otherwise keep it under 40 s.
6. **The 1952 reference** (`python -m kerala_sim.world ref 1952`).
   - Load the approved end-1951 World (`y1951.load_world` or what `world run 1952` uses).
   - Run 1952-01..1952-12 native, seed 1952, with no steering directives (status quo).
   - Write it with the normal `write_run` to `sim/runs/_ref/phaseB-1952/`, replacing what is there.
   - `world diff --ref 1952 <run>` diffs any run of 1952 against it.
   - Commit the reference run produced on this branch.
   - Test: the command runs 1952-01..02 in a temporary folder, and `diff --ref` of a run against itself is empty.
7. **Docs.**
   - In `sim/ENGINES.md`, one paragraph each on the bus and the v2 switch and twins.
   - The report lists:
     - the hazard mapping table;
     - the unmapped keys;
     - the P′ fixture;
     - the 1952 reference's runtime and its headline indicators: population, CPI, rice stock months, approval, strikes
       fired.

## Done when
- Every item is done.
- The new tests pass, and so do the full suite, `test_parity_1951.py`, `test_phaseA_1949_51.py` and
  `test_canon_parity_B.py`.
- `world list` shows the same engine order as before.
- The report has the items above.

## Context
- `sim/design/D11-build-phase-B.md` (rules), `sim/design/D3-coupling.md` §4 (events, dispatch), `sim/design/D7-canon-conditioning.md` §3
- `sim/kerala_sim/world/runner.py` (the existing dispatch, about lines 190–320), `sim/kerala_sim/world/events.py`
- `sim/backtests/bt_phaseA_1949_51.py`, `collab/reports/T-0049.md`

## Review
**Claude, 2026-10-25: accepted.** 450 tests pass, including P′, `test_parity_1951.py` and `test_phaseA_1949_51.py`;
`world list` order unchanged.
- **P′ fixture.** It holds 35 differences, all in 1951-01..02 and all from approved canon: reason A (the
  `wb_sengulam_month` draw) and reason B (A-LG-H1, the new House). The spec's "15 events" counted only the new-House
  side; the fixture's 24 events count both sides (15 new, 9 old). Accepted: both sides are real differences.
- **Design additions, accepted:** `by` and `variants` in `event_map.yaml`; handler bus items are logged but not
  dispatched (dispatch comes with T-0055); `write_run(folder=)`; `runs/LOG.md`.
- **The 1952 reference is kept out of git** (22 MB, mostly 7.5 MB of demography JSON in `world.json`). `.gitignore`
  covers `sim/runs/_ref/*/`; the branch history was rewritten before the merge so the blob never reaches main. It
  rebuilds in about 12 s with `world ref 1952` (D11 R3).
- **Findings from the reference**, for later tasks (D11 R3): CPI spikes 344.6 → 351.5 / 376.9 / 357.9 (T-0056); no
  hazard fires in all of 1952 (T-0057, and T-0055's check); the rice stock falls to 0.75 months in July (T-0053).
- **Moved to T-0054 item 1b:** demography's channels saved as numpy arrays, so a saved World goes to npz and
  `world.json` drops under 1 MB.
