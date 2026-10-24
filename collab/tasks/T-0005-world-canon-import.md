status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude (rewritten after T-0004 was merged; now also covers 1949, formerly T-0009)

# T-0005: Import approved canon runs (Aug 1947 – Dec 1949) into the World

## Read this first: how to work on this task
- **Follow this file literally.** It gives file names, class and function names, signatures and tests. Do not
  rename, add features, or redesign. If something here is wrong or impossible, stop and write `BLOCKED: <reason>` as
  the first line of your report (AGENTS.md rule 6).
- **Where you are.** Your worktree is `C:\Users\anant\kerala-agy\wt\T-0005`, branch `agy/T-0005`. **Never read, write,
  `cd` into or run anything inside `C:\Users\anant\OneDrive\...`.**
- **Python:** `C:\Users\anant\kerala-agy\wt\T-0005\.venv\Scripts\python.exe`. Run tests from
  `C:\Users\anant\kerala-agy\wt\T-0005\sim`. Never `pip install`.
- **Before you start**, run the suite once and note the count (it should be `114 passed`):
  `cd C:\Users\anant\kerala-agy\wt\T-0005\sim; ..\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`
- **The canon run folders are read-only.** Never write into `sim/runs/month-*`, `sim/runs/leg-*`,
  `sim/runs/kickoff-*`, `sim/runs/pol-*`. Tests write only into pytest's `tmp_path`.
- **Do not change existing files** except the three World files named in Scope (`__main__.py`, `README.md`,
  `params/world_modes.yaml`, `params/engines.yaml`), and only as described here.
- Commit on your branch at the end: `T-0005: canon import 1947-1949`.

## Goal
Let the World read the approved month runs, so an approved period can be re-run without re-simulating it and new
engines can run beside it in shadow mode (`sim/BUILD-PLAN.md` §1 and §5). The proof is that re-running every approved
month reproduces the approved months exactly.

## Scope (the only files you may create or change)
- `sim/kerala_sim/world/canon.py` (new)
- `sim/kerala_sim/world/engines/canon_record.py` (new)
- `sim/params/canon_runs.yaml` (new)
- `sim/params/engines.yaml` (add one line)
- `sim/params/world_modes.yaml` (add one rule)
- `sim/kerala_sim/world/__main__.py` (change `run` and `rerun` as below)
- `sim/kerala_sim/world/README.md` (add a section "Importing canon")
- `sim/tests/test_world_canon.py` (new)
- (plus `collab/tasks/T-0005-world-canon-import.md` status line and `collab/reports/T-0005.md`)

## What already exists (from T-0004; read the code, do not change it)
- `kerala_sim/world/contract.py`: `BaseEngine`, `Result`, `Tick`, `labels(start, end)`, `parse_label`.
- `kerala_sim/world/runner.py`: `make_world(seed, engines_path=None, modes_path=None, only=None, modes=None)`,
  `run(world, start, end, canon_source=None, calendar_fn=None)`, `write_run(world, period, tag="", log=True)`.
  In `import` mode the runner calls `engine.load_canon(world, tick, canon_source)` and uses the `Result` it returns.
- `kerala_sim/world/modes.py`: `Modes(rules, default)`, `Modes.from_yaml(path)`, `resolve`, `with_override`.
- `kerala_sim/world/engines/toy.py`: `ToyCanon` shows the import pattern.

## The canon files (facts you can rely on; check them yourself too)
| Run folder | Months | Files |
|---|---|---|
| `sim/runs/month-1947-1948-s1948` | 1947-08 .. 1948-12 (17) | `months.json`, `indicators.csv`, `k7.json`, `draws_fixed.json`, `budget_1124.json`, `summary.md`, `politics/` |
| `sim/runs/month-1949-s1949` | 1949-01 .. 1949-12 (12) | the same, with `budget_1125.json` |
| `sim/runs/leg-1947-1948-s1948`, `leg-1949-s1949` | same spans | `events.json` (a list; each event has a `period` key "YYYY-MM"), `indicators.csv` (first column `month`), `legislature_state.json`, others |
| `sim/runs/kickoff-1948-preview-s1948`, `kickoff-1949-preview-s1949` | — | `kickoff.json` |

- `months.json` is a dict: month label → record. Each record has the keys `climate, draws, events, fired, food,
  indicators, league, money, movements, outcomes`. `record["indicators"]` is a dict whose first key is `period`.
- `indicators.csv` (month runs) has one row per month, first column `period`; the 1949 file has two more columns
  than the 1947–48 file (`usd_per_krs`, `missions`).
- **Files contain non-ASCII characters (◆, ◇, Malayalam names). Always open with `encoding="utf-8"`.** When you
  print to the console, do not print raw event text (the Windows console may fail on these characters); print counts.

## Files to write

### 1. `sim/params/canon_runs.yaml`
```yaml
# Approved canon runs by month span (inclusive). The World imports these in import mode (sim/BUILD-PLAN.md §5).
# Add a row when a year is approved. Paths are run ids under sim/runs/.
- {span: "1947-08..1948-12", month: month-1947-1948-s1948, leg: leg-1947-1948-s1948, preview: kickoff-1948-preview-s1948}
- {span: "1949-01..1949-12", month: month-1949-s1949, leg: leg-1949-s1949, preview: kickoff-1949-preview-s1949}
```

### 2. `sim/kerala_sim/world/canon.py`
```python
"""Read-only access to approved canon runs (sim/params/canon_runs.yaml) for the World's import mode."""
from __future__ import annotations
import json
from dataclasses import dataclass, field
from pathlib import Path
import pandas as pd
import yaml
from .. import paths
from .contract import labels

CANON_RUNS = paths.SIM / "params" / "canon_runs.yaml"

@dataclass
class CanonMonth:
    label: str
    record: dict                                   # months.json[label], unchanged
    indicators_row: dict | None = None             # indicators.csv row for label (NaN -> None), or None if absent
    leg_events: list = field(default_factory=list) # leg run events whose "period" == label, in file order
    leg_indicators: dict | None = None             # leg run indicators.csv row whose "month" == label (NaN -> None)

    def __getitem__(self, k):                      # so engines may write canon.month(l)["food"]
        return self.record[k]

@dataclass
class CanonRun:
    span: str                  # "1947-08..1948-12"
    first: str; last: str      # first and last labels of the span
    month_dir: Path            # sim/runs/<month run>
    leg_dir: Path | None
    preview_dir: Path | None
    def k7(self) -> dict: ...                      # json of month_dir/"k7.json" ({} if missing)
    def draws_fixed(self) -> dict: ...             # month_dir/"draws_fixed.json" ({} if missing)
    def budgets(self) -> dict: ...                 # {"budget_1124": {...}, ...} for every month_dir/"budget_*.json"
    def summary(self) -> str: ...                  # month_dir/"summary.md" text ("" if missing)
    def politics_dir(self) -> Path: ...            # month_dir/"politics" (FileNotFoundError if missing)
    def legislature_state(self) -> Path | None: ...# leg_dir/"legislature_state.json" if it exists
    def preview(self) -> dict: ...                 # preview_dir/"kickoff.json" ({} if missing)

class CanonSource:
    """Pass an instance as `canon_source` to runner.run. Reads lazily and caches each file once."""
    def __init__(self, path: Path = CANON_RUNS, runs_root: Path | None = None): ...
        # runs_root defaults to paths.RUNS; tests may pass another folder
    def spans(self) -> list[CanonRun]: ...
    def covers(self, label: str) -> bool: ...
    def run_for(self, label: str) -> CanonRun: ...        # KeyError if no span covers label
    def month(self, label: str) -> CanonMonth: ...        # KeyError if not covered, or if months.json lacks label
    def last_label(self, label: str) -> str: ...          # last label of the span covering label
    def first_label(self) -> str: ...                     # earliest label of all spans
    def last_canon_label(self) -> str: ...                # latest label of all spans
```
Rules:
- Span strings are `"YYYY-MM..YYYY-MM"`; build the label list with `contract.labels(first, last)`.
- Spans must not overlap: raise `ValueError` in `__init__` if they do.
- Convert pandas NaN to `None` in `indicators_row` and `leg_indicators` (`df.where(pd.notna(df), None)` or a loop).
  Keep numbers as Python `int`/`float` (use `.item()` or `float()`), so the rows compare equal to the JSON values.
- Never write any file.

### 3. `sim/kerala_sim/world/engines/canon_record.py`
```python
from ..contract import BaseEngine, Result

class CanonRecord(BaseEngine):
    """Re-emits the approved month record in import mode, so an imported span's months.json equals the canon file.
    It is the only engine that re-emits canon events; other engines' load_canon only set their own state."""
    key = "canon"
    cadence = frozenset({"M"})
    writes = ("canon.month", "canon.label")

    def load_canon(self, world, tick, canon):
        cm = canon.month(tick.label)
        world.put("canon.month", cm.record, self.key)
        world.put("canon.label", tick.label, self.key)
        rec = cm.record
        ind = {k: v for k, v in rec["indicators"].items() if k != "period"}
        return Result(events=list(rec["events"]), draws=list(rec["draws"]), indicators=ind)

    def step(self, world, tick, due, rng):
        return Result()          # native months have no canon to pass on
```
(Write it exactly like this. `period` is dropped because the runner puts `period` first itself.)

### 4. `sim/params/engines.yaml`: add as the **first** entry
```yaml
- {key: canon, module: kerala_sim.world.engines.canon_record, class: CanonRecord, enabled: true}
```

### 5. `sim/params/world_modes.yaml`: add as the **first** rule (keep the others)
```yaml
  - {years: "1947-1949", engines: [canon], mode: import}
```
and a comment line above it: `# Approved years: the canon engine imports them. T-0006/T-0007 add their engines to this row.`

### 6. `sim/kerala_sim/world/__main__.py` changes
- Add a helper `def parse_span(s: str) -> tuple[str, str]`: `"1949"` → `("1949-01", "1949-12")`;
  `"1947-08..1948-12"` → `("1947-08", "1948-12")`; `"1948-03"` → `("1948-03", "1948-03")`. Clamp the start to
  `"1947-08"` (so `"1947"` → `("1947-08", "1947-12")`).
- `run`: build `canon = CanonSource()` and pass `canon_source=canon` to `runner.run` **if any engine is in import mode
  in any year of the run** (check with `world.mode_of(e.key, y)` for each year in the range); otherwise pass `None`.
- `rerun`: change the positional argument from `year` (int) to `span` (string, parsed with `parse_span`). Make
  `--shadow` optional (default empty: then nothing is overridden and the run just re-imports). Always pass
  `canon_source=CanonSource()`. The override years string is `f"{first_year}-{last_year}"`. Period for `write_run` is
  `f"{start}..{end}"`; tag `"rerun"` plus `"-shadow"` if shadow keys were given plus `"-" + args.tag` if given; the
  seed defaults to the last year of the span.
- Keep everything else as it is.

### 7. README section "Importing canon"
5–10 lines: what `canon_runs.yaml` is; that `canon` re-emits approved months; that other engines implement
`load_canon` to set their state and `handover` to rebuild it before the first native month; the commands
`python -m kerala_sim.world rerun 1947-08..1948-12` and `rerun 1949 --shadow <keys>`.

## Tests: `sim/tests/test_world_canon.py`
Use the real canon runs (they are committed). Build Worlds with only the `canon` engine:
`make_world(seed=..., only=["canon"])` plus `runner.run(world, start, end, canon_source=CanonSource(),
calendar_fn=lambda y, m: [])`. For the run-folder test monkeypatch `kerala_sim.runlog.RUNS` to `tmp_path` and pass
`log=False` (note: `CanonSource()` must still read the real `sim/runs`, so give it `runs_root=paths.RUNS` explicitly
before monkeypatching, or construct it first).
```python
def test_spans_and_cover():           # 2 spans; covers("1947-08") and covers("1949-12"); not covers("1947-07"),
                                      # not covers("1950-01"); first_label()=="1947-08"; last_canon_label()=="1949-12";
                                      # last_label("1948-03")=="1948-12"
def test_month_outside_raises():      # month("1950-01") raises KeyError
def test_overlap_rejected(tmp_path):  # a yaml with overlapping spans -> ValueError
def test_canon_month_fields():        # month("1949-03"): record has the 10 keys; indicators_row["period"]=="1949-03";
                                      # leg_indicators["month"]=="1949-03"; every leg_events item has period "1949-03"
def test_run_files():                 # run_for("1948-05"): k7() non-empty dict; budgets() has "budget_1124";
                                      # politics_dir() exists; legislature_state() exists
def test_import_reproduces_1947_48(): # import 1947-08..1948-12; for every label: world.history[l]["events"] ==
                                      # canon record events, ["draws"] == canon draws, ["indicators"] == canon record
                                      # indicators (compare after json.loads(json.dumps(x)) on both sides)
def test_import_reproduces_1949():    # the same for 1949-01..1949-12
def test_import_across_spans():       # import 1948-11..1949-02 in one run: 4 months, each equal as above
def test_write_run_matches_canon_files(tmp_path, monkeypatch):
                                      # import 1949, write_run(log=False); the written months.json, read back and
                                      # with "by_engine", "proposals", "registry" keys removed from each record, has
                                      # events/draws/indicators equal to the canon file's; the written indicators.csv
                                      # equals the canon indicators.csv on every canon column (pandas, check_dtype=False)
def test_native_canon_is_empty():     # Modes with canon native in 1950; run 1950-01: events == [], indicators == {"period": "1950-01"}
def test_parse_span():                # the four parse_span cases above
```

## Done when
- All tests above pass and the full suite passes (114 + 11).
- `..\.venv\Scripts\python.exe -m kerala_sim.world rerun 1947-08..1948-12 --no-log` and
  `..\.venv\Scripts\python.exe -m kerala_sim.world rerun 1949 --no-log` complete. They write
  `sim/runs/world-...-rerun-s1948` and `...-s1949` in **your worktree** (that is fine; do not commit those run folders:
  run `git status` and leave them untracked, and say so in the report).
- The report gives the test line and the two run ids.

## Checks to run (from `C:\Users\anant\kerala-agy\wt\T-0005\sim`)
- `..\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`
- the two `rerun` commands above
- `git -C C:\Users\anant\kerala-agy\wt\T-0005 status --short` (only Scope files plus the two untracked run folders)

## Context to read first (only these)
- `sim/kerala_sim/world/README.md`, `contract.py`, `runner.py`, `modes.py`, `__main__.py`, `engines/toy.py`
- `sim/tests/test_world.py` (style of the existing tests)
- `sim/runs/month-1949-s1949/indicators.csv`, `sim/runs/leg-1949-s1949/indicators.csv` (heads)
- one month of `sim/runs/month-1949-s1949/months.json` (load it with Python and print the keys; do not print the
  event text)

## Review
Merged 2026-10-22 by Claude. Correct to spec. Gemini rightly reported BLOCKED on one point: `test_world.py`
hard-coded 6 engines (a gap in Claude's spec); Claude changed that test to count only toy engines. Claude also changed
run periods from `A..B` to `A_B` (folder names with `..` are awkward on Windows). 125 tests pass on main; `rerun 1949`
reproduces `month-1949-s1949` exactly (events, draws, indicators).
