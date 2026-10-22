status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude
parallel: runs at the same time as T-0023 and T-0025 (no shared files)

# T-0021: The legacy demography and society engines in the World (batch 6, B6-1)

## Read this first: how to work on this task
- **Follow this file literally.** Every file, function name, signature, YAML key and test name below is fixed. Do not
  rename, merge or "improve" them. If something is wrong or impossible, stop and write `BLOCKED: <reason>` as the
  first line of your report (AGENTS.md rule 6). Do not design around a problem.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0021`, branch `agy/T-0021`. **Never read, write, `cd`
  into or run anything inside `C:\Users\anant\OneDrive\...`.**
- **Python:** `C:\Users\anant\kerala-agy\wt\T-0021\.venv\Scripts\python.exe`; run tests from
  `C:\Users\anant\kerala-agy\wt\T-0021\sim`. Never `pip install`.
- **Before you start** run the full suite from `sim` (it should say `251 passed`; it takes about two minutes) and write
  the number in your report.
- **Read-only:** `sim/runs/`, `state/`, `timeline/`, `sim/periods/` (you call functions from `periods/y1950.py` in
  tests, you do not change it), `sim/kerala_sim/engines/`, `sim/kerala_sim/periodkit.py`.
- **The approved months 1947-08..1949-12 must stay identical** (`tests/test_world_big.py`, `tests/test_world_monthly.py`).
- Commit on your branch at the end with the message `T-0021: demography and society in the World`.

## Goal
The World's population is an interim placeholder (`world/engines/population.py`, A-WO1): after January 1950 it just
continues 1949's growth rate. The real engines exist outside the World: the legacy **demography** engine
(`kerala_sim/engines/demography.py`, yearly, four divisions by religion group, food-shock and policy shocks) and the
legacy **society** engine (`kerala_sim/engines/society.py` via `periodkit.society_year`: literacy, community state,
agitations). Claude's 1950 kickoff (`sim/periods/y1950.py`, functions `demography_1950` and `society_1950`) runs both
for 1950 by hand. This task puts both into the World: from 1950 the population comes from the demography engine
(yearly, spread over the months), and society runs each January. **The kickoff functions are the reference: the World's
1950 results must equal theirs.**

## Scope (the only files you may create or change)
- `sim/kerala_sim/world/engines/population.py` (add a class; keep `PopulationInterim` and `population()` unchanged)
- `sim/kerala_sim/world/engines/society.py` (new)
- `sim/params/demography_shocks.yaml` (new; content below, copy exactly)
- `sim/params/engines.yaml` (step 4)
- `sim/params/world_modes.yaml` (step 4)
- `sim/tests/test_world_demography.py` (new)
- plus the task status line and `collab/reports/T-0021.md`

## Facts (check them yourself)
- `periods/y1950.py` `demography_1950(out)`: loads `runs/kickoff-1949-preview-s1949/kickoff.json`
  `["demography"]["jan1950_groups"]` (the approved 1 January 1950 population by division and group), builds
  `demography.Division` objects, takes the real shocks `shk.load(["real"])` without `famine-1876-78`, adds
  `pk.food_shocks(1950, anom, can)` from `climate.series([1949, 1950], rng)`, and for the malaria case a
  `deaths_mult` shock; then `demography.project(divs, range(1950, 1951), dp, shocks, phi_path=...)`. Read it closely
  and reproduce the "with_malaria" case exactly.
- `society_1950(out)`: the society year from the 1949 kickoff's `society.json["state_jan1950"]`, with the policy built
  from `y1947_1948.OLD` paths at 1947, on the January 1951 groups, rng `default_rng(1950 * 10 + 7)`.
- `population.total` is read by `agriculture` (monthly persons). Its owner is the engine with key `population`.

## What to build

### 1. `sim/params/demography_shocks.yaml` (copy exactly)
```yaml
# Policy shocks to the demography engine in native years (World; A-M50a). Each: {id, from, to (null = open), target,
# op, value, note}. A malaria-control cut in deaths per 1,000 is converted to deaths_mult = 1 - cut / CDR, with the CDR
# of the year before (the engine's own).
malaria:
  - {id: malaria-1950, year: 1950, cdr_cut_per_1000: 0.625, note: "A-M50a: half of A-L6's mid value (1.25) in the first full year"}
  - {id: malaria-1951-on, year_from: 1951, cdr_cut_per_1000: 1.25, note: "A-L6: 1.0-1.5 by 1951, mid value, held"}
```

### 2. `world/engines/population.py`: class `PopulationDemography(BaseEngine)`
```python
class PopulationDemography(BaseEngine):
    """Population from the legacy demography engine in native years (B6-1, replaces A-WO1 from 1950). Import months:
    the interim anchors, as PopulationInterim. Native: each January project the year with demography.project from the
    groups at 1 January (real shocks, food shocks from the year's real climate, the policy shocks in
    demography_shocks.yaml); the monthly total is linear from 1 January to the next 1 January, as the 1949 canon did."""
    key = "population"
    cadence = frozenset({"M"})
    writes = ("population.total", "population.groups", "population.vitals")
    # state: self.divs (dict of demography.Division) | None; self.jan = {year: total}; self.vitals = {year: {cbr, cdr, births, deaths}};
    #        self.cdr_prev (per 1,000)
    # load_canon: exactly PopulationInterim.load_canon (population(y, m)); also put population.groups {} and vitals {}
    # handover: divisions from runs/kickoff-1949-preview-s1949/kickoff.json ["demography"]["jan1950_groups"];
    #           self.cdr_prev from that file's ["demography"]["cdr"]
    # step: if tick.month == 1 (or the year is not projected yet): self._project(tick.year)
    #       total = jan[y] + (jan[y+1] - jan[y]) * (m - 1) / 12; put population.total, groups (the January groups), vitals[y]
    #       indicators: {"population_m": round(total / 1e6, 3)} every month; in January also "cbr", "cdr" (round 2)
    # _project(y): shocks = real (minus famine-1876-78) + pk.food_shocks(y, anom, can) from climate.series([y - 1, y],
    #       np.random.default_rng(<see below>)) + the malaria shock for y as deaths_mult = 1 - cut/1000 / (cdr_prev/1000);
    #       df = demography.project(self.divs, range(y, y + 1), dp, shocks, phi_path={d: (lambda yy: 1.0) for d in divs});
    #       record jan[y] (before), jan[y + 1] (after), vitals (cbr, cdr per 1,000 of the January population, as the
    #       kickoff computes them), cdr_prev = this year's cdr
    # save/load: the division groups, jan, vitals, cdr_prev as population.json
```
The climate rng: `periods/y1950.py` uses `np.random.default_rng(1950)` for `climate.series([1949, 1950], ...)`. Check in
`engines/climate.py` whether the series is random at all for real years (it uses real weather 1901-2015, so the rng may
not matter). If it does matter, use `np.random.default_rng(y)` for year y so 1950 equals the kickoff; report what you
found.

### 3. `world/engines/society.py`: class `Society(BaseEngine)`
```python
class Society(BaseEngine):
    """The legacy society engine in the World (B6-1): each January of a native year, periodkit.society_year for the
    year on that January's population groups, with the policy paths held at 1947 (A-L*, as the 1948-50 kickoffs).
    Import months: nothing (Result()). Handover: the state from runs/kickoff-1949-preview-s1949/society.json
    ["state_jan1950"]."""
    key = "society"
    cadence = frozenset({"M"})
    reads = ("population.groups",)
    writes = ("society.literacy", "society.rows", "society.agitations")
    # step: in January (or the first native month of a year not yet done): rows, sev = pk.society_year(sp, st, y, g, policy,
    #   np.random.default_rng(y * 10 + 7)) with g = population.groups; adult literacy weighted by population as in
    #   society_1950; put the three paths; indicators {"adult_literacy": round(lit, 4)} in January; events: one event per
    #   agitation in sev if sev is a non-empty list (section "society", marker "S", importance "medium", text: describe it
    #   from its fields; look at what society_year returns)
    # build the policy exactly as society_1950 does (copy that code into a helper _policy(g); import y1947_1948 the same way)
    # save/load: st and the years done as society.json
```
Note on the January groups: `society_1950` uses the **1 January 1951** groups for the 1950 society year (the kickoff's
choice). Reproduce that: the society year y uses the groups at the end of year y, which `population.groups` must
therefore expose for the year being projected: put both `{"jan": <groups at 1 Jan y>, "next": <groups at 1 Jan y+1>}`
in `population.groups` and use `next` in society. (Claude's note: this matches the kickoff; it is the convention to keep.)

### 4. Registry and modes
- `engines.yaml`: change the `population` line's class to `PopulationDemography`; add
  `- {key: society,     module: kerala_sim.world.engines.society,     class: Society,          enabled: true}` directly after
  the `population` line.
- `world_modes.yaml`: add `society` at the end of the 1947-1949 import rule's engines list.

### 5. Tests: `sim/tests/test_world_demography.py`
Copy the `restore_wpi_anchors` autouse fixture from `tests/test_world_big.py`. One module-scoped full World run (seed
1950, 1947-08..1951-02, real config: it halts at 1951-02 for the election; that is fine).
```python
def test_import_unchanged(run):        # 1947-08..1949-12 history equals canon (events, draws, indicators)
def test_1950_matches_kickoff(run):    # out = {}; y1950.demography_1950(out): the World's jan[1951] equals
                                       # out["demography"]["with_malaria"]["total_jan1951"] (abs diff < 1e-6), and
                                       # its vitals cbr and cdr for 1950 equal the kickoff's within 1e-9
def test_monthly_linear(run):          # population_m in 1950-07 equals round((jan1950 + (jan1951 - jan1950) * 6/12) / 1e6, 3)
def test_1951_projected(run):          # the January 1951 record has cbr and cdr; jan[1952] exists and is > jan[1951]
def test_malaria_shock_1951(run):      # the 1951 deaths_mult used is 1 - 0.00125 / (cdr_1950 / 1000) (store the shocks you
                                       # applied in vitals[y]["shocks"] to make this testable)
def test_society_1950(run):            # adult_literacy in 1950-01 equals y1950.society_1950(out)["adult_literacy"] within 1e-9
                                       # (run demography_1950 first to fill out)
def test_agriculture_reads_new_pop(run):   # 1950 rice need_t (agriculture.food) uses the new monthly total: need_t in
                                       # 1950-07 / population.total in 1950-07 equals the 1949-07 ratio within 1e-9
def test_save_load(tmp_path):          # both engines: save then load keeps their state
```
Import `periods/y1950.py` in tests with `sys.path.insert(0, str(paths.SIM / "periods"))`.

## Done when
- All new tests pass; the full suite passes (251 + 8 = 259; report the number); `test_world_big.py` and
  `test_world_monthly.py` pass unchanged. Some 1950 numbers in other tests (approval etc.) may move because the
  population path changed: if a test fails **only** because it asserts an exact 1950 value that depended on the interim
  population, report it as BLOCKED with the assertion, do not edit it.
- `..\.venv\Scripts\python.exe -m kerala_sim.world run 1947-08 1951-02 --seed 1950 --tag demog-smoke --no-log`
  completes (it halts at 1951-02); paste population_m for 1950-01, 1950-07, 1950-12, 1951-01, the 1950 and 1951 cbr and
  cdr, and adult_literacy 1950 and 1951. Not canon: write nothing into `timeline/`, `wiki/`, `state/`.
- `git -C C:\Users\anant\kerala-agy\wt\T-0021 diff --stat main` lists only Scope files.

## Checks to run (from `C:\Users\anant\kerala-agy\wt\T-0021\sim`)
- `..\.venv\Scripts\python.exe -m pytest tests\test_world_demography.py -q -p no:cacheprovider`
- `..\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`
- the smoke run; `git -C C:\Users\anant\kerala-agy\wt\T-0021 status --short`

## Context to read first (only these)
- `sim/periods/y1950.py` (all of it), `sim/periods/y1949.py` lines 60-110 (read-only)
- `sim/kerala_sim/engines/demography.py` (Division, project, step), `engines/climate.py` (series), `periodkit.py`
  (food_shocks, society_year), `shocks.py`
- `sim/kerala_sim/world/engines/population.py`, `world/engines/agriculture.py`, `world/engines/hazards.py` (style)
- `sim/tests/test_world_big.py`

## Review
Claude, 2026-10-22: merged (no-ff). Matches the 1950 kickoff exactly (17.119 M -> 17.556 M, CBR 43.39, CDR 17.85,
adult literacy 0.6185); 1951 CDR 16.82 with the full malaria cut. 259 pass in the worktree. Notes for later: food shocks
come from the real climate series, not the World's climate engine (identical while climate imports real rainfall, to
2015); the malaria multiplier divides by the previous year's CDR, as the kickoff does; society uses the 1947 policy paths
(A-M50a, until the 1950 decisions change them).
