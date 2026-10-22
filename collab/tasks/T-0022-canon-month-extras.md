status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude
parallel: dispatched when a batch 6 slot frees; shares only engines.yaml and world_modes.yaml with T-0021 (Claude merges)

# T-0022: The canon months' extras in the World: football, people, flows (batch 6, B6-2)

## Read this first: how to work on this task
- **Follow this file literally.** Every file, function name, signature, YAML key and test name below is fixed. Do not
  rename, merge or "improve" them. If something is wrong or impossible, stop and write `BLOCKED: <reason>` as the
  first line of your report (AGENTS.md rule 6). Do not design around a problem.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0022`, branch `agy/T-0022`. **Never read, write, `cd`
  into or run anything inside `C:\Users\anant\OneDrive\...`.**
- **Python:** `C:\Users\anant\kerala-agy\wt\T-0022\.venv\Scripts\python.exe`; run tests from
  `C:\Users\anant\kerala-agy\wt\T-0022\sim`. Never `pip install`.
- **Before you start** run the full suite from `sim` and write the number in your report.
- **Read-only:** `sim/runs/`, `state/`, `timeline/`, **`sim/periods/`** (you copy logic from the canon scripts; they
  do not change), `sim/kerala_sim/monthly/kits.py`.
- **The approved months 1947-08..1949-12 must stay identical** (`tests/test_world_big.py`, `tests/test_world_monthly.py`).
- Commit on your branch at the end with the message `T-0022: football, people and flows in the World`.

## Goal
The approved canon months (`sim/periods/y1949_canon.py`) contain three blocks the World does not yet simulate, so
native months from 1950 would be thinner than canon:
1. **Football**: the Kerala Football League (8 clubs, double round robin, October to April, `kits.League`) and the
   inter-division championship in May (`kits.match` on division Elo). The 1949-50 season is half played at the end of
   1949 (5 rounds of 14; the December 1949 table is in `runs/month-1949-s1949/months.json["1949-12"]["league"]`).
2. **People**: monthly life-table draws for named real people whose real deaths were not natural or fall later (rule
   P-2, decision D9 of 1948), e.g. "P. Krishna Pillai: natural death (redrawn under D9)", and real natural death dates.
3. **Flows**: yearly amounts with a month and an event (the Hajj pilgrims; Malayalis returning from Malaya, Burma, Ceylon
   and Pakistan), drawn lognormal from a median and a 90th percentile (`amounts_1949`).

## Scope (the only files you may create or change)
- `sim/kerala_sim/world/engines/sport.py` (new)
- `sim/kerala_sim/world/engines/people.py` (new)
- `sim/kerala_sim/world/engines/flows.py` (new)
- `sim/params/sport.yaml` (new; content below)
- `sim/params/people/1950.yaml` (new; content below)
- `sim/params/flows/1950.yaml` (new; content below)
- `sim/params/engines.yaml` (three lines, step 5)
- `sim/params/world_modes.yaml` (step 5)
- `sim/tests/test_world_extras.py` (new)
- plus the task status line and `collab/reports/T-0022.md`

## Facts (check them yourself)
- `y1949_canon.py` `replay_sport_1948()` (lines about 74-100) rebuilds the league at the end of 1948 from the 1948 draws
  (rng `default_rng(1948 * 10 + 3)`), and returns `(league, rounds, rng_sp)`; in 1949 the canon plays rounds 5-13 of the
  1948-49 season with that same `rng_sp` (January to April: rounds {1: (5, 7), 2: (7, 9), 3: (9, 11), 4: (11, 14)}),
  then the May championship and from October the 1949-50 season with `rng_sp2 = default_rng(1949 * 10 + 3)` (lines about
  341-366): `league2 = kits.League(dict(league.clubs))` (Elo carried), `rounds2 = league2.fixtures(rng_sp2)`, rounds
  {10: (0, 2), 11: (2, 4), 12: (4, 5)}.
- 1949's people draw: `pkp = 1 - exp(-0.0095 / 12)` with `rng_pp = default_rng(1949 * 10 + 4)`, one draw a month. It
  never fired in 1949.

## What to build

### 1. `sim/params/sport.yaml` (copy exactly)
```yaml
# Football in the World (B6-2; A-SP1..3 as the canon, A-SP4 below). The league and the championship continue the canon's.
league:
  months: {10: [0, 2], 11: [2, 4], 12: [4, 5], 1: [5, 7], 2: [7, 9], 3: [9, 11], 4: [11, 14]}   # round ranges per month
championship:
  month: 5
  elo: {Malabar: 1560, Travancore: 1550, Cochin: 1530, Canara: 1450}       # as the canon (A-SP3)
  # A-SP4 (Claude, weak): the semi-final pairs and the venue rotate; 1948 and 1949 are the canon's
  rotation:
    1950: {semis: [[Travancore, Malabar], [Cochin, Canara]], venue: "Thrissur"}
    1951: {semis: [[Malabar, Cochin], [Travancore, Canara]], venue: "Thiruvananthapuram"}
    1952: {semis: [[Cochin, Travancore], [Malabar, Canara]], venue: "Kannur"}
```

### 2. `sim/params/people/1950.yaml` (copy exactly)
```yaml
# Named real people in the World, 1950 (rule P-2; D9 of 1948). kind: life_table = a monthly draw with yearly hazard q
# (A-PP1, weak); real_date = a natural death on its real date (sourced in research/real/<year>.md).
people:
  - {name: "P. Krishna Pillai", kind: life_table, q: 0.0100, role: "secretary of the Communist Party of Kerala",
     note: "A-PP1: a man of 44 (life table, weak); real death 1948 by snakebite, redrawn under D9",
     event: "**[[P. Krishna Pillai]]**, secretary of the Communist Party of Kerala, dies (life-table draw).",
     importance: high, section: people, proposal: true}
```
(`proposal: true`: a fired draw for a real person becomes a proposal for the user, like the crown hazard, and the event
text is attached to the proposal, not emitted.)

### 3. `sim/params/flows/1950.yaml` (copy exactly)
```yaml
# Yearly people flows (A-PF1, weak: the 1949 canon's lognormal medians and 90th percentiles, amounts_1949, held for 1950).
flows:
  - {key: hajj_pilgrims, median: 700, p90: 1800, month: 9, day: 23, section: society, importance: low,
     text: "Eid al-Adha: about **{n:,}** pilgrims from Kerala made the Hajj this season (draw, A-PF1)."}
  - {key: malaya_returns, median: 1500, p90: 5000, month: 12, day: 0, section: society, importance: low,
     text: "About **{n:,}** Malayalis returned from Malaya this year, many from estates hit by the Emergency (draw, A-PF1)."}
  - {key: burma_returns, median: 800, p90: 3000, month: 12, day: 0, section: society, importance: low,
     text: "About **{n:,}** Malayalis returned from Burma this year (draw, A-PF1)."}
  - {key: ceylon_returns, median: 1500, p90: 6000, month: 12, day: 0, section: society, importance: low,
     text: "About **{n:,}** Malayalis returned from Ceylon this year under the registration scheme (draw, A-PF1)."}
  - {key: pakistan_returns, median: 150, p90: 600, month: 12, day: 0, section: society, importance: low,
     text: "About **{n:,}** Malayalis came back from Pakistan this year on Kerala passports (draw, A-PF1)."}
```
The draw is `periods/y1947_1948_canon.py`'s `_logn(rng, med, p90)` (copy it into flows.py); `n` is rounded to the
nearest 10.

### 4. The engines
- **`Sport`** (`key = "sport"`, writes `("sport.league", "sport.championship")`):
  - `load_canon`: nothing emitted (Result()). The canon months carry their own sport.
  - `handover` (before the first native month): rebuild the league exactly as the canon left it at 1949-12: replay
    1948 as `replay_sport_1948()` does, then 1949's January-April rounds with the same rng, the May championship and
    the October-December 1949-50 rounds with `default_rng(19493)` exactly in the canon's order (copy the logic; import
    nothing from `periods/`). **Check** that the rebuilt `league2.standings()` equals the canon's 1949-12 table; raise
    `ModeError` if not.
  - `step` (native): months 1-4 play the 1949-50 season's remaining rounds (the `league.months` ranges), month 4 ends
    the season: an event "**X** win the {season} Kerala Football League with N points" (section "sport", marker "S",
    importance "medium"); month 5: the championship with the year's `rotation` entry (penalties as the canon: replay the
    match while drawn), an event naming the winner, the final score and the venue; month 10: a new season
    `kits.League(dict(previous.clubs))` and its fixtures; months 10-12 play its rounds. Use the World rng `rng` for
    native draws. Put `sport.league` = {season, table (standings), results this month} and `sport.championship` when
    played. Indicators: none.
  - save/load: clubs, table, rounds, round index, season as sport.json (the League must round-trip; look at kits.League).
- **`People`** (`key = "people"`, writes `("people.alive",)`): load `params/people/<year>.yaml` in January (or on the
  first native month); each native month, for each life_table person still alive: `p = 1 - exp(-q / 12)`, `r =
  rng.random()`, a draw `{"kind": "people", "title": f"{name}: natural death (life table)", "p", "draw", "fired"}`; when
  fired: mark dead; `proposal: true` -> a proposal {"engine": "people", "kind": "death", "id": f"death-{slug}-{label}",
  "p": p, "text": event text}; otherwise an event. real_date people: an event on their date. `load_canon`: Result().
  save/load: the dead list.
- **`Flows`** (`key = "flows"`, writes `("flows.year",)`): in the first native month of a year with a flows file, draw
  every flow (in file order, World rng) and keep the amounts; in each flow's month emit its event (`text.format(n=...)`)
  and a draw `{"kind": "flow", "id": key, "median", "p90", "value"}`. `load_canon`: Result().

### 5. Registry and modes
- `engines.yaml`: add after the `effects` line, in this order:
  `- {key: sport,       module: kerala_sim.world.engines.sport,       class: Sport,            enabled: true}`
  `- {key: people,      module: kerala_sim.world.engines.people,      class: People,           enabled: true}`
  `- {key: flows,       module: kerala_sim.world.engines.flows,       class: Flows,            enabled: true}`
- `world_modes.yaml`: add `sport, people, flows` at the end of the 1947-1949 import rule's engines list.

### 6. Tests: `sim/tests/test_world_extras.py`
Copy the `restore_wpi_anchors` fixture. A module-scoped full World run, seed 1950, 1947-08..1950-12.
```python
def test_import_unchanged(run):        # 1947-08..1949-12 history equals canon
def test_league_rebuilt_matches_canon():   # the handover's rebuilt 1949-12 table equals the canon's (test the helper)
def test_season_completes(run):        # 1950-04 has the league-winner event; every club has P == 14 in the 1950-04 table
def test_championship(run):            # 1950-05 has one championship event naming one of the four divisions and "Thrissur"
def test_new_season(run):              # 1950-12 table: every club has P == 5 (rounds 0-4 of the new season)
def test_people_draws(run):            # every 1950 month has one people draw for P. Krishna Pillai while alive
def test_people_proposal(tmp_path, monkeypatch):  # a tmp people/1950.yaml with q = 1e6: the death fires in 1950-01 as a
                                       # proposal (no event), and no draws for him afterwards
def test_flows(run):                   # 1950-09 has the Hajj event; 1950-12 has four return events; amounts are multiples
                                       # of 10
def test_save_load(tmp_path):          # the three engines round-trip their state
```

## Done when
- All new tests pass; the full suite passes (report the number); `test_world_big.py` and `test_world_monthly.py`
  unchanged.
- `..\.venv\Scripts\python.exe -m kerala_sim.world run 1947-08 1950-12 --seed 1950 --tag extras-smoke --no-log` completes;
  paste the 1950 sport, people and flow events. Not canon: write nothing into `timeline/`, `wiki/`, `state/`.
- `git -C C:\Users\anant\kerala-agy\wt\T-0022 diff --stat main` lists only Scope files.

## Checks to run (from `C:\Users\anant\kerala-agy\wt\T-0022\sim`)
- `..\.venv\Scripts\python.exe -m pytest tests\test_world_extras.py -q -p no:cacheprovider`
- `..\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`
- the smoke run; `git -C C:\Users\anant\kerala-agy\wt\T-0022 status --short`

## Context to read first (only these)
- `sim/periods/y1949_canon.py` lines 70-160 and 316-370; `sim/periods/y1947_1948_canon.py` lines 146-160 (read-only)
- `sim/kerala_sim/monthly/kits.py` (match, League)
- `sim/kerala_sim/world/engines/hazards.py` (events and proposals style), `world/engines/flows` does not exist yet
- `sim/tests/test_world_big.py`

## Review
Claude, 2026-10-22: merged (no-ff); the world_modes import row conflicted with T-0021/T-0024 and was resolved by
listing all engines (society, commodities, sport, people, flows). 285 pass on main. Smoke 1950: FACT SC win the
1949-50 league, Canara the inter-division championship at Thrissur, Hajj about 300, returns from Malaya, Burma, Ceylon
and Pakistan; Krishna Pillai's hazard did not fire under seed 1950 (any death comes back as a proposal, D9). Eid al-Adha
in month 9 matches 1950 (late September).
