status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude
parallel: dispatched after T-0018 is merged (both change `world/engines/politics.py`)

# T-0019: The 1951 election's system comes from the Constitution (P1-9)

## Read this first: how to work on this task
- **Follow this file literally.** Every file, function name, signature, YAML key and test name below is fixed. Do not
  rename, merge or "improve" them. If something is wrong or impossible, stop and write `BLOCKED: <reason>` as the
  first line of your report (AGENTS.md rule 6). Do not design around a problem.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0019`, branch `agy/T-0019`. **Never read, write, `cd`
  into or run anything inside `C:\Users\anant\OneDrive\...`.**
- **Python:** `C:\Users\anant\kerala-agy\wt\T-0019\.venv\Scripts\python.exe`; run tests from
  `C:\Users\anant\kerala-agy\wt\T-0019\sim`. Never `pip install`.
- **Before you start** run the full suite from `sim` and write the number in your report.
- **Read-only:** `sim/runs/`, `state/`, `timeline/`, `sim/periods/`, all of `sim/kerala_sim/politics/` and
  `sim/kerala_sim/legislature/`. No test or run may write into `state/`.
- Commit on your branch at the end with the message `T-0019: election system from the Constitution`.

## Goal
The user approved (2026-10-22, `timeline/1950/_year.md` section B): **E1** the general election in **February 1951**;
**E2** under **the system the Constituent Assembly adopts in 1950**: MMP if the electoral chapter is decided for MMP by
December 1950, otherwise first past the post; and, from the approved 1949 item C2, **if MMP is adopted its design (house
size, list share, threshold) comes back to the user**. The legislature engine decides the Constitution's contested
questions inside a run, each as a `constitution_question` proposal whose leading option the run then follows ("the run
continues on the recommended branch, pending approval"). This task wires that into the elections adapter (T-0016).

## Scope (the only files you may create or change)
- `sim/kerala_sim/world/engines/legislature.py` (only: the new state path in step 1)
- `sim/kerala_sim/world/engines/politics.py` (only: `_election_cfg` and the system resolution in step 2)
- `sim/params/world_adapters.yaml` (only: the 1951 election entry, step 3)
- `sim/tests/test_world_elections.py` (update the tests that relied on the 1951 entry being unset; add the new tests)
- `sim/tests/test_world_constitution_system.py` (new)
- plus the task status line and `collab/reports/T-0019.md`

## Facts (check them yourself)
- `kerala_sim/legislature/constitution.py`: the question key is `"electoral_system"`, with the options
  `"first past the post kept; a change left to statute"`, `"German-style MMP written into the constitution"`,
  `"list proportional representation"`. `step_process` proposes `constitution_question` with
  `shock.value = {"question": q, "option": res["leading"]}` and an `iso` date; an approved decision is stored in
  `leg.constitution["decisions"]["question:electoral_system"]`. `Legislature.proposals` holds the proposals.
- `PoliticalWorld.run_election(year, rng, system=..., rule=...)` supports systems `fptp`, `mmp` and `pr`.

## What to build

### 1. `world/engines/legislature.py`
`writes` gains `"legislature.constitution"`. In `step`, after `self.leg.step(...)`, put:
```python
{"stage": <leg.constitution.get("stage")>,
 "electoral_system": <option or None>, "electoral_source": "approved" | "run" | None, "electoral_label": "YYYY-MM" | None}
```
where the option is `decisions["question:electoral_system"]["option"]` if that decision exists (source `approved`, label
None), else the option of the **first** `constitution_question` proposal in `self.leg.proposals` whose
`shock["value"]["question"] == "electoral_system"` (source `run`, label = its `iso[:7]`), else None. In `load_canon`
put `{"stage": None, "electoral_system": None, "electoral_source": None, "electoral_label": None}`; in `handover` nothing
new (the first native `step` puts it).

### 2. `world/engines/politics.py`
- `reads` gains `"~legislature.constitution"` (lagged: politics runs before the legislature).
- `_election_cfg(year)` now returns `(month, system, autonomous, cfg_entry)` where `cfg_entry` is the whole dict for that
  year (so the caller can read `cutoff` and `mmp_rule`); update the one call site.
- When the configured `system` is `"constitution"`, resolve it at the election month:
  ```python
  SYSTEM_OF_OPTION = {"first past the post kept; a change left to statute": "fptp",
                      "German-style MMP written into the constitution": "mmp",
                      "list proportional representation": "pr"}
  con = <world.get("~legislature.constitution", self.key), {} on KeyError>
  opt = con.get("electoral_system")
  if opt and (con.get("electoral_source") == "approved" or (con.get("electoral_label") or "9999") <= cfg_entry["cutoff"]):
      system = SYSTEM_OF_OPTION[opt]
  else:
      system = "fptp"                    # E2 (c): not decided by the cutoff -> the existing law
  ```
- If the resolved system is `mmp` (or `pr`) and `cfg_entry.get("mmp_rule")` is None: **do not run the election**; add the
  proposal `{"engine": "politics", "kind": "electoral_design_needed", "id": f"electoral-design-{y}", "p": 1.0, "text":
  f"The Constituent Assembly adopted {opt} ({con.get('electoral_source')}, {con.get('electoral_label')}). Approve the
  design before the {y} election: house size, constituency/list split, threshold (approved 1949 item C2)."}` and halt
  (`world.halt = {"label", "engine", "reason": "the electoral design is needed (C2)"}`) unless autonomous. With
  `mmp_rule` set (a key of `kerala_sim.politics.systems.RULES`), pass `rule=` as `PoliticalWorld.run_election` expects
  (read its signature: it takes a rule name in `rule`).
- Record the resolution in the general_election proposal's `result`: `"system_source": "constitution: <opt> (<source>,
  <label>)"` or `"constitution: not decided by <cutoff>, fptp"`.
- Add `"A-PO-E2"` to the step's assumptions when the system came from the Constitution.

### 3. `sim/params/world_adapters.yaml`
The 1951 entry becomes (keep the comments above it, and replace the old trailing comment):
```yaml
    "1951": {month: "1951-02", system: constitution, cutoff: "1950-12", mmp_rule: null}   # approved E1 (a), E2 (c),
                                            # 2026-10-22: February 1951; the Assembly's electoral chapter if decided
                                            # by December 1950, else FPTP; an MMP design comes back to the user (C2)
```

### 4. Tests
- `tests/test_world_elections.py`: tests that assumed the real config halts at 1951-01 must now write a tmp config with
  `{month: null, system: null}` for 1951 (via `Politics.ADAPTERS_PATH`); keep their assertions. Report which you changed.
- `tests/test_world_constitution_system.py` (new; copy the `restore_wpi_anchors` fixture):
```python
def test_state_written():              # a full World (seed 1950) to 1950-12: legislature.constitution exists in state with the
                                       # four keys; print it
def test_resolution_fptp_when_undecided(tmp_path):   # unit test of the resolution: con {} -> fptp; con with a run label
                                       # "1951-01" and cutoff "1950-12" -> fptp; label "1950-11" with the MMP option -> mmp;
                                       # source approved -> its option whatever the label (put the resolution in a small
                                       # module-level function resolve_system(con, cutoff) and test that)
def test_real_config_runs_feb_1951():  # real config, seed 1951: the run halts at 1951-02 (an election held, or the design
                                       # needed); report which, the electoral_system state, and the proposal text
def test_mmp_design_needed(tmp_path, monkeypatch):   # force con = MMP adopted (approved): monkeypatch the lagged read
                                       # or the legislature state; with mmp_rule null the run halts at 1951-02 with an
                                       # electoral_design_needed proposal and no general_election proposal
def test_mmp_rule_set(tmp_path, monkeypatch):        # same, with mmp_rule "germany_2023": a general_election proposal with
                                       # result.system "mmp" and system_source starting "constitution:"
```

## Done when
- All tests pass; the full suite passes (report the number); `test_world_big.py` passes unchanged.
- `..\.venv\Scripts\python.exe -m kerala_sim.world run 1947-08 1951-12 --seed 1951 --tag consys-smoke --no-log`: paste the
  HALT line, the legislature.constitution state at 1950-12, and the election or design proposal text. Not canon: write
  nothing into `timeline/`, `wiki/`, `state/`.
- `git -C C:\Users\anant\kerala-agy\wt\T-0019 diff --stat main` lists only Scope files.

## Checks to run (from `C:\Users\anant\kerala-agy\wt\T-0019\sim`)
- `..\.venv\Scripts\python.exe -m pytest tests\test_world_constitution_system.py tests\test_world_elections.py -q -p no:cacheprovider`
- `..\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`
- the smoke run; `git -C C:\Users\anant\kerala-agy\wt\T-0019 status --short`

## Context to read first (only these)
- `sim/kerala_sim/world/engines/politics.py`, `world/engines/legislature.py`, `world/runner.py`
- `sim/kerala_sim/legislature/constitution.py` lines 60-90 and 398-480 (read-only); `politics/world.py` lines 440-460
- `sim/params/world_adapters.yaml`; `sim/tests/test_world_elections.py`
- `timeline/1950/_year.md` section B

## Review
Merged 2026-10-22 by Claude. To spec; 5 new tests (251 on the branch). Smoke run, seed 1951 (not canon): the electoral
chapter was still undecided in December 1950 (the Assembly reaches it in January 1951), so FPTP. HALT at 1951-02 with
a general_election proposal: KSC 129 of 160, majority. The MMP-design halt and a set mmp_rule are both covered by tests.
