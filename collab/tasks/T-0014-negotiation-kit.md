status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude
parallel: runs at the same time as T-0015 (no shared files)

# T-0014: K7 negotiation kit v1 and a `negotiations` World engine (P1-2)

## Read this first: how to work on this task
- **Follow this file literally.** Every file, function name, signature, YAML key and test name below is fixed. Do not
  rename, merge or "improve" them. If something is wrong or impossible, stop and write `BLOCKED: <reason>` as the
  first line of your report (AGENTS.md rule 6). Do not design around a problem.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0014`, branch `agy/T-0014`. **Never read, write, `cd`
  into or run anything inside `C:\Users\anant\OneDrive\...`.**
- **Python:** `C:\Users\anant\kerala-agy\wt\T-0014\.venv\Scripts\python.exe`; run tests from
  `C:\Users\anant\kerala-agy\wt\T-0014\sim`. Never `pip install`.
- **Before you start** run the full suite from `sim`: `..\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`.
  It should say `195 passed`. Write the number in your report.
- **Read-only:** everything under `sim/runs/`, `state/`, `timeline/`, and **`sim/periods/` (not one byte changes)**.
- Commit on your branch at the end with the message `T-0014: negotiation kit v1 and negotiations engine`.

## Goal
The approved canon made its "K7" draws (the other side's answer in a negotiation, the month something happens, a
party's line) with menus written as Python inside the canon scripts: `sim/periods/y1947_1948_canon.py` (lines about
226-272, 16 draws) and `sim/periods/y1949_canon.py` (`k7_1949`, lines about 102-151, 23 draws). The results are in
`sim/runs/month-1947-1948-s1948/k7.json` and `sim/runs/month-1949-s1949/k7.json`. This task:
1. ports both menu lists **exactly** into YAML files (`sim/params/negotiations/1947-1948.yaml`, `1949.yaml`);
2. writes a kit that draws them and **reproduces both k7.json files exactly** from the canon rng;
3. adds a `negotiations` engine that imports 1947-49 and, in native years, draws the menus of a year file if one
   exists, returning every canon-setting outcome as a **proposal** for the user (never as an event). No 1950 file is
   written in this task (Claude writes the 1950 menus later with the user).

## Scope (the only files you may create or change)
- `sim/kerala_sim/world/kits/negotiate.py` (new)
- `sim/params/negotiations/1947-1948.yaml` (new)
- `sim/params/negotiations/1949.yaml` (new)
- `sim/params/negotiations/README.md` (new; the schema below, a few lines)
- `sim/kerala_sim/world/engines/negotiations.py` (new)
- `sim/params/engines.yaml` (one line, step 5)
- `sim/params/world_modes.yaml` (add `negotiations` to the 1947-1949 import list, step 5)
- `sim/tests/test_negotiate.py` (new)
- plus the task status line and `collab/reports/T-0014.md`

## Facts (check them yourself before coding)
- `kits.negotiate(rng, key, options, mods)` in `sim/kerala_sim/monthly/kits.py` draws **one** `rng.random()` and
  returns `{"negotiation": key, "probs": {...rounded 3...}, "draw": r, "outcome": ..., "mods": mods or {}}`. Note
  that the canon passes the menu's **title** as `key` (so `"negotiation"` holds the title). Reuse this function; do
  not re-implement it.
- The canon rngs: `np.random.default_rng(SEED * 10 + 2)` with SEED 1948 (1947-48 file) and 1949 (1949 file). All
  draws of a file are made at the start, in the order written.
- 1947-48 special cases: `un_ga_day` is not a menu: `{"outcome": str(int(rng.integers(4, 29))), "probs":
  {"uniform 4-28": 1.0}, "draw": None}`; `mahe_rising` has the modifier `{"France agreed in principle to a referendum":
  {"rising": 0.5}}` only if the earlier `mahe_france` outcome starts with `"agrees"`, else `{}`. After drawing, the
  canon adds `id` (the dict key) and `month` (from `when_k7`, lines about 262-268; keys missing there get `None`) to
  each result, and `setdefault("negotiation", key)`.
- 1949: k7.json entries have the keys `negotiation, probs, draw, outcome, mods` and no `id`/`month` (check this).

## The YAML schema (write it into `sim/params/negotiations/README.md` too)
```yaml
year: "1949"                    # or "1947-1948"
seed_offset: 2                  # canon rng = default_rng(canon_seed * 10 + seed_offset)
menus:                          # drawn in this order, one rng call each
  - key: cpk_switch             # the result's key (k7.json key)
    title: "Month the CPK leaves the agitation line (approved C1 draw: parliamentary)"   # passed to kits.negotiate
    options: {"1949-02": 0.2, "1949-03": 0.3, "1949-04": 0.3, "1949-05": 0.2}           # order kept
    mods: {"India's railway strike collapses on 9 March": {"1949-03": 1.3, "1949-04": 1.3}}   # optional, static
    mods_if:                    # optional: added to mods when an EARLIER menu's outcome matches
      - {menu: mahe_france, startswith: "agrees", reason: "France agreed in principle to a referendum", mult: {rising: 0.5}}
    kind: menu                  # menu (default) | uniform_int (then lo, hi: rng.integers(lo, hi); no options)
    month: "1948-06"            # optional: month the outcome is known; or {from_menu: <key>} = that menu's outcome
    canon: true                 # default true: in native years the outcome is a proposal for the user
```
Copy every title, option string, weight and modifier **character for character** from the scripts. YAML strings
with `:` or quotes must be quoted. Keep option order exactly as written in Python (dict order is the draw order).

## Files to write

### 1. `sim/kerala_sim/world/kits/negotiate.py`
```python
"""K7 negotiation kit v1 (sim/BUILD-PLAN.md P1-2): menus as data (sim/params/negotiations/<year>.yaml), drawn with
kits.negotiate so the probabilities are the canon's. A-NG1: all of a year's menus are drawn at the year's first month,
in file order (as the canon did); A-NG2: a canon-setting outcome in a native year is a proposal, never applied."""

@dataclass(frozen=True)
class Menu:
    key: str
    title: str
    options: dict
    mods: dict
    mods_if: tuple
    kind: str = "menu"
    lo: int | None = None
    hi: int | None = None
    month: object = None        # str | {"from_menu": key} | None
    canon: bool = True

@dataclass
class MenuFile:
    year: str
    seed_offset: int
    menus: list                 # list[Menu] in file order

def load(year: str, folder: Path | None = None) -> MenuFile | None:
    """sim/params/negotiations/{year}.yaml (utf-8) or None if the file does not exist. Validate: keys unique; kind
    menu needs options; uniform_int needs lo and hi; mods_if refers only to menus earlier in the file (else ValueError)."""

def draw_menu(menu: Menu, rng, done: dict) -> dict:
    """menu: mods = dict(menu.mods) plus, for each mods_if item whose earlier outcome (done[item["menu"]]["outcome"])
    startswith item["startswith"] (or equals item["equals"] when given), mods[item["reason"]] = item["mult"];
    return kits.negotiate(rng, menu.title, menu.options, mods). Pass `mods` as {} when empty (kits returns mods or {}).
    uniform_int: {"outcome": str(int(rng.integers(menu.lo, menu.hi))), "probs": {f"uniform {lo}-{hi - 1}": 1.0},
    "draw": None}."""

def month_of(menu: Menu, done: dict) -> str | None:
    """menu.month if a string; done[from_menu]["outcome"] if {"from_menu": k}; else None."""

def draw_file(mf: MenuFile, rng) -> dict:
    """{key: result} for every menu in order (draw_menu with the results so far)."""
```

### 2. `sim/params/negotiations/1947-1948.yaml` and `1949.yaml`
Port the two lists. For 1947-48 also port `month` for every key from `when_k7` (fixed strings stay strings; values
taken from another draw become `{from_menu: <key>}`, e.g. `treaty_india: {from_menu: treaty_month}`,
`un_ga_day: {from_menu: un_ga}`). 1949 menus have no `month` (leave it out).

### 3. `sim/kerala_sim/world/engines/negotiations.py`
```python
"""K7 negotiations in the World (P1-2). Import (1947-49): the canon run's k7.json outcomes as state, nothing emitted.
Native: at the first native month of a year with a menu file, draw the whole file (A-NG1) with this engine's World
rng; each month, every drawn menu whose month is this month (or, with no month, the first native month) with
canon true becomes a proposal (A-NG2); canon false outcomes become draws only. A year without a file draws nothing."""

class Negotiations(BaseEngine):
    key = "negotiations"
    cadence = frozenset({"M"})
    writes = ("negotiations.outcomes",)        # {key: outcome string} for every drawn or imported menu so far

    # __init__: self.outcomes = {}; self.drawn_years = set(); self.pending = {}  (label -> list of (menu, result))
    # load_canon(world, tick, canon): if canon.run_for(tick.label) not seen yet: for k, v in run.k7().items():
    #   self.outcomes[k] = v["outcome"]; world.put("negotiations.outcomes", dict(self.outcomes), self.key); Result()
    # step(world, tick, due, rng):
    #   y = str(tick.year); if y not in self.drawn_years: mf = load(y); self.drawn_years.add(y);
    #     if mf: results = draw_file(mf, rng); for each menu: lbl = month_of(menu, results) or tick.label;
    #       if lbl < tick.label: lbl = tick.label; self.pending.setdefault(lbl, []).append((menu.key, menu.canon, results[menu.key]))
    #   for (k, canon_flag, r) in self.pending.pop(tick.label, []):
    #     self.outcomes[k] = r["outcome"]
    #     draws.append({"kind": "negotiation", "id": k, **r})
    #     if canon_flag: proposals.append({"engine": "negotiations", "kind": "negotiation", "id": f"k7-{k}-{y}",
    #        "p": r["probs"].get(r["outcome"], 1.0), "text": f"{r['negotiation']}: {r['outcome']}", "options": r["probs"]})
    #   world.put("negotiations.outcomes", dict(self.outcomes), self.key)
    #   return Result(draws=draws, proposals=proposals, assumptions=["A-NG1", "A-NG2"])
    # save/load: json of outcomes, drawn_years (list), pending (label -> list of [key, canon, result]) in folder/"negotiations.json"
```

### 4. `sim/tests/test_negotiate.py`
```python
def test_load_both_files():          # 16 menus in 1947-1948 and 23 in 1949, keys in k7.json order
def test_load_missing_year():        # load("1950") is None
def test_load_rejects_bad(tmp_path): # duplicate key -> ValueError; mods_if naming a later menu -> ValueError
def test_replay_1949():              # draw_file(load("1949"), default_rng(19492)) == the 1949 k7.json exactly (==, every
                                     # key, every field)
def test_replay_1947_1948():         # draw_file(load("1947-1948"), default_rng(19482)): for every key, the fields
                                     # negotiation, probs, draw, outcome, mods equal k7.json's exactly; and month_of(menu,
                                     # results) equals k7.json's "month" for every key
def test_mods_if():                  # a tiny MenuFile in tmp_path: when the earlier outcome matches, mods has the reason;
                                     # when not, mods == {}
def test_uniform_int():              # lo 4, hi 29: outcome is a string between "4" and "28"; probs {"uniform 4-28": 1.0}
def test_engine_import():            # make_world(seed=1949, only=["canon", "negotiations"]); run 1949-01..1949-02 with
                                     # CanonSource(): history events/draws/indicators equal the canon records';
                                     # state negotiations.outcomes has "cpk_switch" == "1949-04" and the 1948 "league"
def test_engine_native_with_file(tmp_path, monkeypatch):
                                     # point the engine at a tmp folder holding a "1950.yaml" with two menus (one canon
                                     # true with month "1950-03", one canon false): run 1947-08..1950-04 with only
                                     # canon+negotiations: the 1950-03 record has one proposal from "negotiations"; the
                                     # canon-false draw appears in 1950-01's draws; outcomes in state have both keys.
                                     # Make the folder configurable for this: add a class attribute FOLDER = None that
                                     # load() uses when set (document it in the docstring).
def test_engine_native_no_file():    # run to 1950-02 with the real params: no negotiation draws or proposals in 1950
def test_engine_save_load(tmp_path):
```

### 5. Registry and modes
- `sim/params/engines.yaml`: add directly after the `hazards` line:
  `- {key: negotiations, module: kerala_sim.world.engines.negotiations, class: Negotiations,   enabled: true}`
- `sim/params/world_modes.yaml`: add `negotiations` at the end of the engines list of the 1947-1949 import rule.

## Done when
- All new tests pass; the full suite passes (195 + 11 = 206; report the number you see); `test_world_big.py` unchanged
  and passing.
- `..\.venv\Scripts\python.exe -m kerala_sim.world run 1947-08 1950-12 --seed 1950 --tag k7-smoke --no-log` completes
  (no 1950 file, so no 1950 negotiation output is expected; say so in the report). Not canon: write nothing into
  `timeline/`, `wiki/`, `state/`.
- `git -C C:\Users\anant\kerala-agy\wt\T-0014 diff --stat main` lists only Scope files (plus report and status line).

## Checks to run (from `C:\Users\anant\kerala-agy\wt\T-0014\sim`)
- `..\.venv\Scripts\python.exe -m pytest tests\test_negotiate.py -q -p no:cacheprovider`
- `..\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`
- the smoke run above; `git -C C:\Users\anant\kerala-agy\wt\T-0014 status --short`

## Context to read first (only these)
- `sim/periods/y1947_1948_canon.py` lines 205-272, `sim/periods/y1949_canon.py` lines 100-152 (read-only)
- `sim/kerala_sim/monthly/kits.py` (`negotiate`)
- `sim/kerala_sim/world/canon.py` (`CanonRun.k7`), `world/engines/hazards.py` (a recent engine in the same style),
  `world/runner.py`, `world/README.md`
- `sim/tests/test_hazard.py` (test style, the WPI fixture)

## Review
Merged 2026-10-22 by Claude. To spec; 11 tests; 217 pass on main with T-0015. Both k7.json files replay exactly from the
YAML: 1949 field for field, 1947-48 on every drawn field and month, including the conditional Mahé modifier and the UN
day draw. No 1950 menu file yet. 1950's negotiations (Commonwealth admission if it fell in 1950, Mahé after France's
answer, Point Four, the Pakistan trade talks carried over) are canon design work for Claude and the user, written as
sim/params/negotiations/1950.yaml when the 1950 proposal is drafted.
