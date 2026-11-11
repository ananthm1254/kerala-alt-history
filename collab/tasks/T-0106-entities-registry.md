status: open
runner: subagent (Sonnet), one long session; then T-0107 in the same session; worktree C:\Users\anant\kerala-oc\T-0106, branch sn/T-0106 from main
created: 2026-11-11 by Claude

# T-0106: Named entities, build step 1: the registry and the importers (D14 §8 step 1)

## Goal
One registry of people, organisations, firms, institutions and agencies (`world.entities`), saved with the World,
filled by importers from what already exists. **No simulated number changes**: every other channel stays
bit-identical. Design: `sim/design/D14-named-entities.md` — read §2 (inventory), §4.1-4.4 (kinds, record, state,
tiers) and §8 step 1 only; the user approved §9 U1-U7 (all kinds in the registry; behaviour later).

## Rules
- Python: `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe`, from `sim/`.
  Full suite: `python -m pytest tests -q -n auto --dist loadgroup -p no:cacheprovider | tail -5`; one known failure
  (`test_calendar.py::test_eligibility_follows_memberships`). **Always parallel (`-n auto --dist loadgroup`), never single-core, and do not deselect the calendar test.** Targeted test files may run alone. Approved runs are read-only and untracked: read them
  from `C:/Users/anant/OneDrive/Documents/Claude/kerala-alt-history/sim/runs/` or set `KSIM_RUNS` (paths.py).
- New state is plain JSON (framework review R2: `World.save` silently skips anything else). Output through `| tail`.
- §2's "lacks" column was written from reading; confirm each importer's source against the code before using it.

## Build
1. `sim/kerala_sim/world/entities.py`: the record of §4.2 as a dataclass; ids `<kind>:<slug>` (persons keep their
   legacy key in `aka`: `P00042`, the name string); a `Registry` with add, get, by legacy key, by kind/tier, link,
   append history; save/load as `entities/<kind>.jsonl` in the World folder; tiers and their caps as params
   (`params/entities.yaml`).
2. The World holds it (`world.entities`), saved and loaded with the World; no engine reads it yet.
3. Importers (`tools/entities_import.py` or the module), each idempotent: `state/politicians.csv`, `params/people/*.yaml`,
   `state/registries/offices.yaml` and `params/cabinet.yaml` (offices as `holds` links with dates),
   `params/community.yaml` organisations, the party leaders (`politics/leaders.py` / `leaders.yaml`),
   `wiki/_meta/entities.yaml`, and named bodies in approved canon only where a seed list already exists (do not
   parse prose). Each entity carries `source`, `marker`, `canon` and `page` where known.
4. `world check` rules: every legacy key the engines use resolves to one entity; no two entities share a legacy key;
   links point to existing ids; a person's `end` is not before a dated role.
5. Tests: import into the approved 1955 World and save/load round trip identical; every imported key resolves; the
   1955 steering replay and the full suite unchanged (the registry is read by nobody).
Report in `collab/reports/T-0106.md`: counts by kind and tier, keys that did not resolve, sources §2 had wrong.
Commit per item (`git add` your files only), then go straight on to T-0107.
