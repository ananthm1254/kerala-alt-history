status: open
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude
depends: T-0004 merged

# T-0005: Import approved canon runs into the World

## Goal
Let the World read approved month runs so an approved period can be re-run without re-simulating it, and new engines
can run beside it in shadow mode (`sim/BUILD-PLAN.md` §1, §5). The proof is exact reproduction of the approved
Aug 1947 – Dec 1948 batch.

## Scope
- `sim/kerala_sim/world/canon.py`
- `sim/kerala_sim/world/engines/canon_record.py`
- `sim/params/canon_runs.yaml`
- `sim/params/engines.yaml` (add one entry)
- `sim/params/world_modes.yaml` (add import rows)
- `sim/tests/test_world_canon.py`
- `sim/kerala_sim/world/README.md` (a section on import)

## Spec
### `sim/params/canon_runs.yaml`
```yaml
# approved canon runs by month span; the World imports these in import mode
- {span: "1947-08..1948-12", month: month-1947-1948-s1948, leg: leg-1947-1948-s1948, preview: kickoff-1948-preview-s1948}
# 1949 is added by T-0009 once its runs are committed
```
### canon.py
- `CanonMonth` (dataclass): `label`, `record` (the month dict exactly as in `months.json`: events, draws, indicators,
  outcomes, climate, food, money, fired, movements and any other key), `indicators_row` (the matching row of the run's
  `indicators.csv` as a dict, if the file has one), `leg_events` (that month's events from the `leg-*` run's
  `events.json`, matched by date), `leg_indicators` (that month's row from the `leg-*` run's `indicators.csv`).
- `CanonRun`: run-level files: `k7.json`, `draws_fixed.json`, any `budget_*.json`, `summary.md` text, path to
  `politics/` and to the leg run's `legislature_state.json`.
- `CanonSource(path_to_canon_runs_yaml)`: `.month(label) -> CanonMonth`, `.run_for(label) -> CanonRun`,
  `.covers(label) -> bool`, `.last_label(label) -> str` (last month of the span containing label). Read-only: never
  writes into `sim/runs/`.
- Read each file once and cache it. Inspect the real files to get the shapes; do not guess field names.

### engines/canon_record.py
Engine key `canon`, cadence M, writes `canon.month` (the current `CanonMonth.record`). In import mode its
`load_canon` returns a `Result` whose events, draws and indicators are the canon month's, unchanged. In native mode
`step` returns an empty `Result` (there is no canon to pass on). It is the only engine that re-emits canon events, so
the World's `months.json` for an imported span equals the canon file.

### world_modes.yaml
Prepend: `{years: "1947-1948", engines: [canon], mode: import}` (the existing shadow rule stays for other engines).
Note in a comment that T-0006 and T-0007 add their engines to the import row.

### Runner integration
`python -m kerala_sim.world rerun 1947-08..1948-12` (accept a span as well as a year) builds a `CanonSource` from
`canon_runs.yaml` automatically. If T-0004's CLI needs a small change for this, make it in `world/__main__.py` and
`world/runner.py` and list it in the report (add those two files to the change list; nothing else).

## Done when
- A test runs the World over 1947-08..1948-12 in import mode into a tmp folder and asserts, for every month, that the
  run's `months.json` events, draws and indicators equal `sim/runs/month-1947-1948-s1948/months.json`'s (deep
  equality after a JSON round trip), and that `indicators.csv` rows match the canon `indicators.csv` column by column
  for the columns the canon file has.
- A test that `CanonSource` refuses a month outside every span.
- The full suite passes.

## Checks to run
- From `sim/`: `..\.venv\Scripts\python.exe -m pytest tests -q`
- `..\.venv\Scripts\python.exe -m kerala_sim.world rerun 1947-08..1948-12 --seed 1948 --tag import-check` and report the
  run id (this one may write to `sim/runs/`; it is not canon)

## Context to read first
- `sim/kerala_sim/world/README.md` and `contract.py`, `runner.py` (from T-0004)
- `sim/runs/month-1947-1948-s1948/` (all files; read `months.json` for two months only)
- `sim/runs/leg-1947-1948-s1948/events.json`, `indicators.csv` (heads)

## Review
