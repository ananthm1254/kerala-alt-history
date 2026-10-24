status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude (rewritten after T-0005 was merged)
parallel: runs at the same time as T-0006 (no shared files)

# T-0008: World tools: run diff and consistency check v0

## Read this first: how to work on this task
- **Follow this file literally.** If something is wrong or impossible, stop and write `BLOCKED: <reason>` as the first
  line of your report (AGENTS.md rule 6).
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0008`, branch `agy/T-0008`. **Never read, write, `cd`
  into or run anything inside `C:\Users\anant\OneDrive\...`.**
- **Python:** `C:\Users\anant\kerala-agy\wt\T-0008\.venv\Scripts\python.exe`; tests from
  `C:\Users\anant\kerala-agy\wt\T-0008\sim`. Never `pip install`.
- **Before you start** run the suite (it should be `125 passed`).
- **Read-only:** `sim/runs/*` canon folders and `state/`. Tests copy what they need into `tmp_path` and change only
  the copies.
- **Another task (T-0006) is changing `engines.yaml`, `world_modes.yaml` and the README at the same time. Do not touch
  those three files** (this task does not need them).
- Commit on your branch at the end: `T-0008: diff and check`.

## Goal
Two tools Claude uses to review every run and re-run: a **diff** between two runs, and a **consistency check** of one
run (`sim/BUILD-PLAN.md` §5, P0).

## Scope (the only files you may create or change)
- `sim/kerala_sim/world/diff.py`
- `sim/kerala_sim/world/check.py`
- `sim/params/checks.yaml`
- `sim/kerala_sim/world/__main__.py` (add two subcommands; change nothing else in it)
- `sim/tests/test_world_tools.py`
- (plus the task status line and `collab/reports/T-0008.md`)

## Facts about the run folders (check them yourself)
- A canon month run (`sim/runs/month-1949-s1949`) and a World run (`sim/runs/world-<A>_<B>-<tag>-s<seed>`) both have
  `months.json` (label → record with at least `events`, `draws`, `indicators`) and `indicators.csv` (first column
  `period`). World runs may also have `shadow/<key>/months.json` (label → `{"events": [...], "draws": [...],
  "indicators": {...}, ...}`).
- An event is a dict; the fields that identify it are `y`, `m`, `day`, `section`, `text` (some canon events may lack
  `y`/`m`; then use the month label of the record they are in). Draws have `kind` and often `title`, `p`, `draw`,
  `fired`.
- Files contain non-ASCII text: open with `encoding="utf-8"`; when printing to the console, write the report to a
  file and print only a short ASCII summary line.

## Files to write

### 1. `sim/kerala_sim/world/diff.py`
```python
def load_run(folder: Path, shadow: str | None = None) -> dict:
    """{"months": dict, "indicators": pd.DataFrame | None}. With shadow=key, months come from
    folder/"shadow"/key/"months.json" and indicators from those records' "indicators" dicts."""

def event_key(ev: dict, label: str) -> tuple:
    """(y, m, day, section, text) with y, m from the label when missing."""

def diff(a: Path, b: Path, tol: float = 1e-9, shadow: str | None = None) -> dict:
    """Compare run a with run b (b may be read from its shadow folder). Returns
    {"only_a": [labels], "only_b": [labels],
     "indicators": [{"label", "column", "a", "b"}],     # numeric |a-b| > tol, or non-numeric a != b, or present in one only
     "events_added": [{"label", "event"}],              # in b not a, by event_key
     "events_removed": [{"label", "event"}],            # in a not b
     "draws_changed": [{"label", "index", "a", "b"}]}   # by position in the month's draws list: kind, draw or fired differ;
                                                         # a list-length difference is reported as extra positions
    Compare indicators from the months.json records (record["indicators"]), not from the csv."""

def report_md(d: dict, a_name: str, b_name: str) -> str:
    """Markdown: a header line with counts, then one section per non-empty list (tables for indicators and draws,
    bullet lists for events with the event text). Empty diff -> the single line 'No differences.'"""
```

### 2. `sim/params/checks.yaml`
```yaml
# Consistency rules for `python -m kerala_sim.world check RUN` (sim/BUILD-PLAN.md P0, P4-3).
# kind: continuity | range | sum | agree | registry; severity: error | warn. Columns absent from a run are skipped.
- {id: pop-continuity,  kind: continuity, column: population_m,      max_rel_change: 0.01, severity: error}
- {id: cpi-continuity,  kind: continuity, column: cpi_1939_100,      max_rel_change: 0.25, severity: warn}
- {id: approval-range,  kind: range,      column: govt_approval_pct, lo: 0,  hi: 100, severity: error}
- {id: intention-range, kind: range,      columns: [intention_ksc, intention_cpk], lo: 0, hi: 1, severity: error}
- {id: rain-range,      kind: range,      column: rain_pct_normal,   lo: 0,  hi: 400, severity: warn}
- {id: stock-range,     kind: range,      column: rice_stock_months, lo: 0,  hi: 12,  severity: warn}
- {id: intention-sum,   kind: sum,        prefix: intention_, at_most: 1.000001, severity: error}
- {id: pop-agree,       kind: agree,      a: population_m, b: econ_population_m, rel_tol: 0.005, severity: warn}
- {id: office-dead,     kind: registry,   severity: error}
```

### 3. `sim/kerala_sim/world/check.py`
```python
def load_rules(path: Path = paths.SIM / "params" / "checks.yaml") -> list[dict]: ...

def check(run_folder: Path, rules: list[dict] | None = None, offices_path: Path | None = None) -> list[dict]:
    """Apply every rule to the run's indicators (taken from months.json records, in label order). Each finding:
    {"id", "severity", "label", "message", "values"}.
    continuity: |x_t / x_{t-1} - 1| > max_rel_change (skip when either value is None or 0)
    range:      x < lo or x > hi (for each listed column)
    sum:        the sum of all columns starting with `prefix` > at_most (skip months with none of them)
    agree:      both columns present and |a/b - 1| > rel_tol
    registry:   for each office term in offices_path (default paths.STATE / "registries" / "offices.yaml") whose
                holder has a death date (look at the file's real structure; if it has no death dates at all, return a
                single finding with severity "warn" and message "registry has no death dates; rule skipped"), a term
                that is open during a month of the run after the holder's death is an error. Also apply the run's own
                registry updates (record["registry"] items with "kind": "death", "person", "date") if any exist.
    Missing columns -> the rule is skipped silently."""

def report_md(findings: list[dict], run_name: str) -> str:
    """'All checks passed.' or a table: severity, id, label, message."""
```

### 4. `sim/kerala_sim/world/__main__.py`: add two subcommands (change nothing else)
```
diff A B [--tol 1e-9] [--shadow KEY]     A and B are run ids under paths.RUNS, or paths to folders
check RUN [--rules PATH]
```
- `diff`: write the markdown to `<B folder>/diff_<A name>.md` (with `--shadow KEY`: `diff_<A>_shadow_<KEY>.md`) and print
  one ASCII line: `diff A -> B: 0 only-a, 0 only-b, 3 indicators, 1 events added, 0 removed, 0 draws`.
- `check`: write `<RUN folder>/check.md`; print `check RUN: N errors, M warnings`; exit code 1 if any error.
- Resolve a name that is not an existing path as `paths.RUNS / name`.

## Tests: `sim/tests/test_world_tools.py`
Copy `sim/runs/month-1949-s1949/months.json` and `indicators.csv` into `tmp_path / "a"` and `tmp_path / "b"` and edit
the copies.
```python
def test_diff_identical():           # diff(a, b) of two identical copies: every list empty; report "No differences."
def test_diff_indicator():           # change 1949-05 cpi_1939_100 in b's months.json by +1.0: exactly one indicator entry
def test_diff_tolerance():           # change it by 1e-12: no entry at tol 1e-9
def test_diff_event_removed():       # remove the first event of the first month that has events: one events_removed
def test_diff_event_added():         # append an event to 1949-07: one events_added
def test_diff_draw_changed():        # flip "fired" in the first draw of 1949-01 (if it has one; pick the first month with
                                     # a draw): one draws_changed
def test_diff_month_only_one_side(): # delete "1949-12" from b: only_a == ["1949-12"]
def test_diff_shadow(tmp_path):      # b/shadow/health/months.json with one event in 1949-03: diff(a, b, shadow="health")
                                     # reports it as added... and 11 only_a months (the shadow file has one month): assert
                                     # events_added has 1 item and only_a has 11 labels
def test_check_clean():              # check(a) on the canon copy: no errors (warnings allowed); print nothing
def test_check_continuity():         # set 1949-06 population_m to 1.05 x 1949-05: one pop-continuity error
def test_check_range():              # govt_approval_pct 120 in 1949-02: one approval-range error
def test_check_sum():                # intention_ksc 0.9 and intention_cpk 0.3 in 1949-04: one intention-sum error
def test_check_registry(tmp_path):   # a small offices yaml in tmp_path in the real file's structure with a holder who died
                                     # 1949-03-01 and an open term: errors for 1949-04 onward (assert >= 1 and the first
                                     # label is 1949-04)
def test_cli_diff_and_check(tmp_path):  # run main(["diff", str(a), str(b)]) and main(["check", str(a)]) (catch SystemExit
                                     # for check); the two .md files exist
```

## Done when
- All tests pass and the full suite passes (125 + 14 = 139; if T-0006 merges first the base count will be higher;
  report the number you see).
- `python -m kerala_sim.world check month-1949-s1949` and `... check month-1947-1948-s1948` run on the real canon
  folders **without writing into them**: for this one run, pass a `--out` option that sends `check.md` to
  `tmp`/your worktree root instead (add `--out PATH` to the `check` subcommand; default stays the run folder). Paste
  the two summary lines and any error findings in your report. Findings on canon runs are information for Claude,
  not bugs to fix: do not change canon files.

## Checks to run (from `C:\Users\anant\kerala-agy\wt\T-0008\sim`)
- `..\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`
- `..\.venv\Scripts\python.exe -m kerala_sim.world check month-1949-s1949 --out ..\check_1949.md` (then delete
  `..\check_1949.md` or leave it untracked; do not commit it)
- `git -C C:\Users\anant\kerala-agy\wt\T-0008 status --short`

## Context to read first (only these)
- `sim/kerala_sim/world/README.md`, `__main__.py`, `canon.py`
- `sim/runs/month-1949-s1949/indicators.csv` (head), one month of its `months.json` (print keys, not text)
- `state/registries/offices.yaml` (read-only; learn its structure)
- `sim/tests/test_world_canon.py` (style)

## Review
Merged 2026-10-22 by Claude. To spec; 14 tests. Claude added a guard: reports about canon runs (`month-`, `leg-`,
`kickoff-`, `pol-`) never go into those folders but into `sim/runs/scratch/`; `diff` gained `--out`. Canon checks:
0 errors, 1 warning (offices registry has no death dates). 148 tests pass on main.
