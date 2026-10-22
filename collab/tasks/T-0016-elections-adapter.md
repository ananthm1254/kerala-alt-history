status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude
parallel: dispatched after T-0015 is merged (both change `world/engines/politics.py`)

# T-0016: Elections in the World: run a general election when the user has set it, then stop (P1-7)

## Read this first: how to work on this task
- **Follow this file literally.** Every file, function name, signature, YAML key and test name below is fixed. Do not
  rename, merge or "improve" them. If something is wrong or impossible, stop and write `BLOCKED: <reason>` as the
  first line of your report (AGENTS.md rule 6). Do not design around a problem.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0016`, branch `agy/T-0016`. **Never read, write, `cd`
  into or run anything inside `C:\Users\anant\OneDrive\...`.**
- **Python:** `C:\Users\anant\kerala-agy\wt\T-0016\.venv\Scripts\python.exe`; run tests from
  `C:\Users\anant\kerala-agy\wt\T-0016\sim`. Never `pip install`.
- **Before you start** run the full suite from `sim` and write the number in your report.
- **Read-only:** everything under `sim/runs/`, `state/`, `timeline/`, `sim/periods/`, and all of
  `sim/kerala_sim/politics/` (the politics engine itself does not change). **No test or run may write into
  `state/`** (in particular `state/politicians.csv`; `PoliticalWorld.save(folder)` without `registry_path` is safe).
- Commit on your branch at the end with the message `T-0016: elections adapter and run halt`.

## Goal
Kerala's last general election in the politics state was 1946 with a 5-year term (`runs/month-1949-s1949/politics/
state.json`: `last_election` 1946, `term_years` 5), so one is due in 1951. Today the politics adapter only adds a
proposal "general election due" and runs on. An election result is canon, and so are its month and its electoral
system, which the Constituent Assembly may still change: **those are the user's to set**. This task:
1. adds an `elections` block to `sim/params/world_adapters.yaml` where the user sets the month and system per election;
2. in the politics adapter: when an election is due and not set, emits a proposal and **halts** the run; when it is
   set, runs `PoliticalWorld.run_election` in that month, emits the result as a proposal with a markdown report, and
   **halts** unless the World runs autonomously;
3. adds a halt to the World runner (stop after the month, record why) and shows it in the CLI and the run folder.

## Scope (the only files you may create or change)
- `sim/kerala_sim/world/state.py` (only: the `halt` attribute, and keep it in `save`/`load` if those write World fields)
- `sim/kerala_sim/world/runner.py` (only: `run` stops on halt; `write_run` writes halt and election reports)
- `sim/kerala_sim/world/__main__.py` (only: `cmd_run` and `cmd_rerun` print the halt line)
- `sim/kerala_sim/world/engines/politics.py` (only the election part of `step`, and a helper)
- `sim/params/world_adapters.yaml` (only: the new keys under `politics:`)
- `sim/tests/test_world_elections.py` (new)
- plus the task status line and `collab/reports/T-0016.md`

## Facts (check them yourself before coding)
- `PoliticalWorld.run_election(year, rng, system=None, ...)` (politics/world.py about line 446) runs
  `election.run` and, with `apply=True` (the default), applies the result: members, government (`government.form`),
  `last_election = year`, history. It returns a dict with at least `parties` ({party key: {"seats", "share", ...}}),
  `turnout`, `house`, `system`, `seats_table` (a DataFrame) and, after applying, `government`. It may add a
  `hung_assembly` proposal to `pw.proposals`. `kerala_sim.politics.report.results(res, pw)` returns a markdown report.
- `pw.due(year)` is True when `year >= last_election + term_years`.
- The adapter today, in `step`: builds `is_election_due` and appends a `general_election_due` proposal once a year.
  Replace exactly that block with step 4 below.
- `runner.run(world, start, end, ...)` loops `step_month` over the labels. `write_run` saves months, indicators,
  proposals, shadow folders and `world.save(...)`.

## What to build

### 1. `sim/params/world_adapters.yaml`, under `politics:` add (keep the existing keys)
```yaml
  # General elections (A-PO-E1): the World runs one only in a month the user has set. Until then a due election
  # halts the run at January of the due year with a proposal. system: fptp | mmp (as PoliticalWorld.run_election).
  elections:
    "1951": {month: null, system: null}     # due: 1946 + 5 years. Month and system are the user's (the Constituent
                                            # Assembly's electoral chapter may change the system)
  autonomous: false   # true only for long exploratory runs: elections are run and applied without halting (never canon)
```

### 2. `World.halt` (state.py)
`self.halt: dict | None = None` in `__init__`. A halt is `{"label": "YYYY-MM", "engine": key, "reason": str}`. If
`World.save`/`World.load` persist a list of fields, add `halt` to it; otherwise leave save/load alone.

### 3. Runner and CLI
- `runner.run`: after each `step_month`, `if world.halt: break` (the halting month is complete and in history).
- `runner.write_run`: put `"halt": world.halt` into the `inputs` dict given to `runlog.Run`; after
  `save_json("proposals", ...)` write, for every proposal that has a `report_md` key, the file
  `r.dir / "reports" / f"{proposal['id']}.md"` (utf-8). proposals.json stays complete (it keeps `report_md`).
- `__main__.cmd_run` / `cmd_rerun`: after writing the run, if `world.halt`, print one ASCII line
  `HALT at {label} ({engine}): {reason}`. Exit code stays 0.

### 4. The politics adapter (`world/engines/politics.py`)
Add a helper and replace the old due block:
```python
def _election_cfg(self, year: int) -> tuple[str | None, str | None, bool]:
    """(month, system, autonomous) from world_adapters.yaml politics.elections[str(year)] (None, None if absent)."""

# in step(), replacing the old `is_election_due ... general_election_due` block:
y = tick.year
if self.pw.due(y) and y not in self._election_done_years:
    month, system, autonomous = self._election_cfg(y)
    if month is None:
        if y not in self._election_due_years:
            self._election_due_years.add(y)
            res_proposals.append({"engine": "politics", "kind": "general_election_due", "p": 1.0,
                "id": f"election-due-{y}",
                "text": f"General election due in {y} (last {self.pw.last_election}, term {self.pw.term_years} years). "
                        f"Set politics.elections.\"{y}\".month and system in sim/params/world_adapters.yaml."})
            if not autonomous:
                world.halt = {"label": tick.label, "engine": self.key,
                              "reason": f"general election due in {y}: month and system not set"}
    elif tick.label == month:
        n_before = len(self.pw.proposals)
        res = self.pw.run_election(y, rng, system=system or self.pw.system)
        self._election_done_years.add(y)
        seats = {k: int(v["seats"]) for k, v in res["parties"].items()}
        shares = {k: round(float(v["share"]), 4) for k, v in res["parties"].items()}
        gov = res.get("government") or {}
        res_proposals.append({"engine": "politics", "kind": "general_election", "p": 1.0, "id": f"election-{y}",
            "text": f"General election {month} ({res['system']}): seats {seats}; government "
                    f"{'/'.join(gov.get('parties', []))} ({gov.get('type', '?')}, {gov.get('seats', '?')}/{res['house']})",
            "result": {"seats": seats, "shares": shares, "turnout": float(res["turnout"]), "house": int(res["house"]),
                       "system": res["system"], "government": {k: gov.get(k) for k in ("parties", "type", "seats", "hung")}},
            "report_md": report.results(res, self.pw)})
        for p in self.pw.proposals[n_before:]:                 # e.g. hung_assembly
            res_proposals.append({"engine": "politics", **p})
        indicators_extra = {"election_held": 1, **{f"seats_{k}": v for k, v in seats.items()}}
        if not autonomous:
            world.halt = {"label": tick.label, "engine": self.key,
                          "reason": f"general election held in {month}: results are proposals for the user"}
```
- Add `self._election_done_years: set[int] = set()` to `__init__` and to save/load (like `_election_due_years`).
- Merge `indicators_extra` (default `{}`) into the returned indicators. Read `res["turnout"]` etc. defensively only if
  a key is really missing (check the real dict first; report what you found).
- Keep `world.put("politics.proposals_seen", ...)` consistent: after the election, set it to `len(self.pw.proposals)`
  so the existing new-proposals loop does not repeat the election's proposals (order the code so it runs after).
- `from ...politics import report` at the top. Add `"A-PO-E1"` to the step's assumptions list.

### 5. Tests: `sim/tests/test_world_elections.py`
Copy the `restore_wpi_anchors` autouse fixture from `tests/test_world_big.py`. Make the adapter's config injectable:
add a class attribute `ADAPTERS_PATH = None` to `Politics` (None = the real `world_adapters.yaml`) used by
`_load_adapters` in that module, and in tests write tmp copies of the real YAML with the `elections` block changed.
```python
def test_due_not_set_halts():           # real config; run 1947-08 -> 1951-12: the run stops at 1951-01; world.halt
                                        # label "1951-01", engine "politics"; history has no label after 1951-01; the
                                        # 1951-01 record has the general_election_due proposal; 1950 has no halt
def test_halt_written(tmp_path, monkeypatch):  # same run; write_run with paths.RUNS monkeypatched to tmp_path (look at
                                        # how runlog chooses its folder; if it cannot be redirected, BLOCKED): the run
                                        # folder's inputs/meta record the halt (find where runlog writes `inputs`)
def test_election_runs_and_halts(tmp_path):   # tmp config 1951: {month: "1951-03", system: fptp}: run to 1951-12: stops
                                        # at 1951-03; a general_election proposal with result.seats summing to
                                        # result.house... if MMP list seats make that untrue, sum to the seat total the
                                        # result reports; report_md is a non-empty string; indicator election_held == 1;
                                        # politics state last_election == 1951
def test_election_autonomous(tmp_path): # same with autonomous: true: no halt; the run reaches 1951-12; exactly one
                                        # general_election proposal in 1951
def test_reports_written(tmp_path, monkeypatch):  # the run folder has reports/election-1951.md
def test_import_unchanged():            # with the halting real config, 1947-08..1949-12 history equals canon exactly
def test_no_state_writes():             # the mtime and size of state/politicians.csv are the same before and after
                                        # test_election_runs_and_halts's kind of run (run it again here)
def test_save_load_election_years(tmp_path):
```
The 1947-08 -> 1951 runs are slow: build them once per config with module-scoped fixtures.

## Done when
- All new tests pass; the full suite passes (report the number); `test_world_big.py` (it runs to 1950-12, before the
  halt) passes unchanged.
- From `sim`: `..\.venv\Scripts\python.exe -m kerala_sim.world run 1947-08 1951-12 --seed 1951 --tag elec-due --no-log`
  prints the HALT line at 1951-01. Then, with a **temporary** local edit of world_adapters.yaml setting 1951 to
  `{month: "1951-03", system: fptp}` (undo it before committing; the committed file keeps `null`), run
  `... --tag elec-smoke --no-log` and paste the HALT line, the general_election proposal's `text` and the first 30
  lines of `reports/election-1951.md` into the report. **Nothing here is canon**: write nothing into `timeline/`,
  `wiki/`, `state/`.
- `git -C C:\Users\anant\kerala-agy\wt\T-0016 diff --stat main` lists only Scope files (plus report and status line),
  and `git diff main -- sim/params/world_adapters.yaml` shows `month: null, system: null` for 1951.

## Checks to run (from `C:\Users\anant\kerala-agy\wt\T-0016\sim`)
- `..\.venv\Scripts\python.exe -m pytest tests\test_world_elections.py -q -p no:cacheprovider`
- `..\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`
- the two runs above; `git -C C:\Users\anant\kerala-agy\wt\T-0016 status --short`

## Context to read first (only these)
- `sim/kerala_sim/world/engines/politics.py`, `world/runner.py`, `world/state.py`, `world/__main__.py`,
  `sim/kerala_sim/runlog.py`
- `sim/kerala_sim/politics/world.py` lines 440-500 and `politics/report.py` (read-only)
- `sim/params/world_adapters.yaml`; `sim/tests/test_world_big.py`, `sim/tests/test_world_news.py`

## Review
Merged 2026-10-22 by Claude. To spec; 8 tests; 225 pass on main with T-0014 and T-0015. state/politicians.csv was untouched.
Smoke runs (not canon):
- unset 1951: HALT at 1951-01;
- set to 1951-03 fptp: HALT at 1951-03 with a general_election proposal and reports/election-1951.md (trial result KSC 100 of
  160, majority).
A combined in-memory run on main (all engines, seed 1951) halts at 1951-01 with election-due-1951 and a legislature
constitution question. The 1951 month and system are the user's to set.
