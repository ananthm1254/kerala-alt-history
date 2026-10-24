status: done
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude

# T-0032: The MMP trigger: the Congress's fear of losing an FPTP majority, and outside pressure

## Read this first: how to work on this task
- **Follow this file literally.** Every file, function name, signature, YAML key, indicator name and test name below is
  fixed. Do not rename, merge or "improve" them. If something is wrong or impossible, stop and write
  `BLOCKED: <reason>` as the first line of your report. Do not design around a problem.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0032`, branch `agy/T-0032`. **Never read, write, `cd`
  into or run anything inside `C:\Users\anant\OneDrive\...`.**
- **Python:** if `C:\Users\anant\kerala-agy\wt\T-0032\.venv\Scripts\python.exe` does not exist, use
  `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe` **only as the interpreter**,
  always with the working directory `C:\Users\anant\kerala-agy\wt\T-0032\sim`. Never `pip install`.
- **Before you start** run the full suite from `sim` (`python -m pytest -q`; it should say `318 passed`) and write the
  number in the report.
- **Read-only:** `sim/runs/`, `state/`, `timeline/`, `sim/periods/`, the data CSVs, every file not in Scope.
- **Hard constraints:**
  - (a) Every World indicator, event, draw and proposal **before 1952-01** must be identical with and without this task
    (test 1).
  - (b) The February 1951 election result must not change: the new `p_majority` key is added to the result, and nothing
    else in it changes.
  - (c) The fear estimate must use its **own** random generator (below), never the engine's `rng`, so it changes no other
    draw.
- Commit on your branch at the end with the message `T-0032: MMP trigger (fear of losing an FPTP majority, outside pressure)`.

## Scope (the only files you may create or change)
- `sim/kerala_sim/politics/election.py` (one key added in `tabulate`)
- `sim/kerala_sim/politics/world.py` (one new method)
- `sim/kerala_sim/world/engines/politics.py` (the trigger)
- `sim/params/mmp_trigger.yaml` (new)
- `sim/tests/test_mmp_trigger.py` (new)
- the task status line (set it to `done`) and `collab/reports/T-0032.md`

## Goal
The user approved (timeline/1951/_year.md part 1, G3 (a) and G4, 2026-10-22): the Constitution keeps FPTP and leaves a
change to statute. **The Congress brings an MMP bill when it fears losing under FPTP**: each year, the politics engine
estimates the Congress's chance of losing an FPTP majority at an election held now. When that chance passes a fear
threshold (0.35), the World raises a proposal for the user. Outside pressure (a US or British word in private, from a
negotiation menu that sets a World fact) lowers the threshold by 0.10 that year. The proposal is not applied
automatically: the user approves the bill and its design, as with every other proposal.

## What to build

### 1. `sim/kerala_sim/politics/election.py`, `tabulate`
Inside `if mc:`, add one key to `d["seats_mc"]`:
`"p_majority": float((seats_mc[:, j] > res_house / 2).mean())`, where `res_house = int(sum(seats.values()))` (the
same value as `res["house"]`). Compute `res_house` once before the loop. Nothing else changes.

### 2. `sim/kerala_sim/politics/world.py`, `PoliticalWorld`
```python
def majority_risk(self, year: int, party: str, seed: int, mc: int = 200) -> float:
    """Chance that `party` would NOT win a majority under FPTP at an election held now: 1 - p_majority of `party`
    from election.run(self, year, rng, system="fptp", mc=mc, registry=False), with rng = np.random.default_rng(seed).
    Does not change the world (election.run does not; run_election is NOT called). Returns 1.0 if `party` is not in
    the result."""
```

### 3. `sim/params/mmp_trigger.yaml` (new): copy exactly
```yaml
# The MMP trigger (timeline/1951/_year.md part 1, G3 (a) and G4, approved by the user 2026-10-22; A-51b, Claude's
# numbers, weak). Each year from from_year, in `month`, the politics engine estimates the governing party's chance of
# losing an FPTP majority at an election held now (election Monte Carlo, `mc` draws). If it reaches `threshold`
# (lowered by pressure_cut in a year when the World fact pressure_fact has one of pressure_values), the World raises
# an "electoral_reform_mmp" proposal for the user. One proposal at most; nothing is applied automatically.
from_year: 1952
month: 1
party: kerala_state_congress
threshold: 0.35
pressure_fact: western_pressure
pressure_values: ["voiced in private"]
pressure_cut: 0.10
mc: 200
```

### 4. `sim/kerala_sim/world/engines/politics.py`
- Add `"~effects.facts"` to the class's `reads` tuple.
- Module helper `_load_trigger() -> dict`: read `paths.SIM / "params" / "mmp_trigger.yaml"` (utf-8); `{}` if the file
  does not exist. Read it **at call time** (not at import), so a test can monkeypatch `paths.SIM` or the function.
- `__init__`: `self._mmp_proposed = False`; `self.mmp_risk = {}` (year -> risk).
- In `step`, just before `approval_val = self.pw.approval()`:
  ```
  cfg = _load_trigger()
  if cfg and y >= cfg["from_year"] and tick.month == cfg["month"] and y not in self.mmp_risk \
          and (self.pw.system or "fptp") == "fptp":
      risk = self.pw.majority_risk(y, cfg["party"], seed=int(world.seed) * 1000 + y, mc=int(cfg["mc"]))
      self.mmp_risk[y] = risk
      facts = world.get("~effects.facts", self.key) in try/except KeyError -> {} (and {} if None)
      pressure = facts.get(cfg["pressure_fact"]) in cfg["pressure_values"]
      thr = cfg["threshold"] - (cfg["pressure_cut"] if pressure else 0.0)
      indicators_extra["ksc_majority_risk"] = round(risk, 3)
      indicators_extra["mmp_fear_threshold"] = round(thr, 3)
      if risk >= thr and not self._mmp_proposed:
          self._mmp_proposed = True
          res_proposals.append({"engine": "politics", "kind": "electoral_reform_mmp", "id": f"mmp-reform-{y}",
              "p": 1.0, "risk": risk, "threshold": thr, "pressure": bool(pressure),
              "text": (f"The Congress, fearing defeat under first-past-the-post (chance of losing its majority "
                       f"{risk:.0%} against a threshold of {thr:.0%}{', lowered by outside pressure' if pressure else ''}), "
                       f"brings a bill for German-style MMP. The design (house size, split, threshold) is the user's "
                       f"(approved G4).")})
  ```
  (`indicators_extra` is the dict that the step already merges into the indicators; make sure it exists before this
  point.) Add `"A-51b"` to `assumptions` in the years the trigger runs.
- `save`: write `mmp_trigger.json` = `{"proposed": self._mmp_proposed, "risk": {str(k): v}}`; `load` reads it back if
  present.

### 5. Tests: `sim/tests/test_mmp_trigger.py`
Use the halt-clearing helper pattern of `tests/test_world_development.py` (`_run_through`) and module-scoped World
fixtures, run with `CanonSource()` and seed 1950.
```python
def test_unchanged_before_1952():       # a World run to 1951-12 with this task equals one with the trigger disabled
                                        # (monkeypatch _load_trigger to return {}): every label's indicators, events,
                                        # draws and proposals are identical
def test_1951_result_unchanged():       # the 1951-02 election proposal's "result" seats equal KSC 97, CPK 37,
                                        # community lists 22, Muslim League 4 (the approved draw) and its text is
                                        # unchanged apart from nothing (compare with the run that has the trigger off)
def test_p_majority_key():              # election.run on a PoliticalWorld (the World's pw at 1951-03) with mc 50:
                                        # every party's seats_mc has p_majority in [0, 1]; the parties' p_majority sum
                                        # to at most 1
def test_majority_risk_deterministic(): # same seed twice -> same value; the pw's state (approval, seats) unchanged
def test_indicator_1952():              # the real config: 1952-01 has ksc_majority_risk and mmp_fear_threshold 0.35
                                        # (no pressure fact); no such indicator before 1952-01
def test_fires_with_low_threshold():    # monkeypatch _load_trigger to the real config with threshold 0.0: a proposal
                                        # kind "electoral_reform_mmp", id "mmp-reform-1952", in 1952-01; only one in
                                        # 1952-1953 (run to 1953-01)
def test_never_with_high_threshold():   # threshold 1.01: no such proposal through 1953-01
def test_pressure_lowers_threshold():   # put effects.facts {"western_pressure": "voiced in private"} before 1952-01
                                        # (monkeypatch the politics engine's world.get for "~effects.facts" or set the
                                        # effects engine's facts dict): mmp_fear_threshold == 0.25 in 1952-01
```

## Done when
- The suite passes from `sim` (`318 + the new tests`), with the count and the time in the report.
- The report gives `ksc_majority_risk` for 1952-01 and 1953-01 in the real-config run (seed 1950), and says whether
  the trigger fired.

## Context to read first (only these)
- `sim/kerala_sim/politics/election.py` (`run`, `tabulate`), `sim/kerala_sim/politics/world.py` (`run_election`,
  `due`, `system`), `sim/kerala_sim/world/engines/politics.py`, `sim/tests/test_world_development.py`,
  `sim/tests/test_world_elections.py`.

## Review
Merged 2026-10-22 by Claude. 8 tests, 326 pass on main after the merge. Claude read the politics engine diff: the trigger uses its own generator (seed * 1000 + year) and the January indicator, as specified; the 1951 election is unchanged. In the 1951 kickoff (30 seeds) the fear measure is 18% in January 1952, 26% in 1953 and 39% in 1954, and the trigger fires in 25 seeds (4 in 1953, 21 in 1954).
