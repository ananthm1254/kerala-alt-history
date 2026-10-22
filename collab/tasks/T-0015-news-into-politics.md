status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-22 by Claude
parallel: runs at the same time as T-0014 (no shared files). T-0016 (elections) waits for this task.

# T-0015: News into politics: hazard events move opinion in native months

## Read this first: how to work on this task
- **Follow this file literally.** Every file, function name, signature, YAML key and test name below is fixed. Do not
  rename, merge or "improve" them. If something is wrong or impossible, stop and write `BLOCKED: <reason>` as the
  first line of your report (AGENTS.md rule 6). Do not design around a problem.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0015`, branch `agy/T-0015`. **Never read, write, `cd`
  into or run anything inside `C:\Users\anant\OneDrive\...`.**
- **Python:** `C:\Users\anant\kerala-agy\wt\T-0015\.venv\Scripts\python.exe`; run tests from
  `C:\Users\anant\kerala-agy\wt\T-0015\sim`. Never `pip install`.
- **Before you start** run the full suite from `sim`: `..\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`.
  It should say `195 passed`. Write the number in your report.
- **Read-only:** everything under `sim/runs/`, `state/`, `timeline/`, `sim/periods/`, and **all of
  `sim/kerala_sim/politics/`** (the politics engine itself does not change; only its World adapter does).
- Commit on your branch at the end with the message `T-0015: news into politics`.

## Goal
In native months the politics adapter (`sim/kerala_sim/world/engines/politics.py`) calls `pw.step` with
`"events": []`, so strikes, riots and epidemics drawn by the `hazards` engine never reach opinion: approval runs
37.4 -> 36.5 through 1950 whatever happens. The canon scripts passed news to politics as **event dicts** (see
`sim/periods/y1949_canon.py` around lines 231-290 and `y1947_1948_canon.py` around 371-378), e.g.
`{"grievance": {"religion": 0.08}, "target": {"community": ["muslim"]}}` or `{"approval": -0.005}`. This task maps
each fired hazard to such an event (data in `sim/params/politics_news.yaml`, written for you below), feeds it to
politics from the **next** month for a set number of months, and adds a place for dated news (empty for now).

## Scope (the only files you may create or change)
- `sim/kerala_sim/world/news.py` (new)
- `sim/params/politics_news.yaml` (new; content below, copy exactly)
- `sim/kerala_sim/world/engines/politics.py` (only the changes in step 3)
- `sim/tests/test_world_news.py` (new)
- plus the task status line and `collab/reports/T-0015.md`

## Facts (check them yourself before coding)
- Event dicts as `sim/kerala_sim/politics/sentiment.py` uses them: `grievance` {issue: size} added to that month's
  "hurt" for the target cells (issues: `land, wages, prices, jobs, caste, language, religion, corruption, crown,
  india`); `approval` (a number) added to that month's approval target; optional `salience` {axis: size}; `target`
  {community: [...], class: [...], division: [...], language: [...]} (see `sentiment.filt`; communities `savarna,
  avarna, bonded, christian, muslim`; classes `owner, tenant, labourer, worker, middle, business`; divisions
  `travancore, cochin, malabar, canara`; languages `malayalam, other`). An event acts only in the step it is passed
  to, so lasting news must be passed again each month.
- The `hazards` engine (in `engines.yaml` before politics or after: it does not matter, see below) writes
  `hazards.outcomes` = {hazard key: outcome dict} each month (in import months, the canon month's outcomes).
- The World supports lagged reads: an engine that lists `"~hazards.outcomes"` in `reads` gets last month's value
  with `world.get("~hazards.outcomes", self.key)` (KeyError when there is none yet, e.g. the first month or a test
  World without the hazards engine: treat that as `{}`). Because the read is lagged, run order does not matter.
- Canon politics in 1947-49 never received hazard news. So news from **imported** months must not be applied:
  the first native month after the handover gets no hazard news.

### `sim/params/politics_news.yaml` (copy exactly)
```yaml
# How World news moves the politics engine (sim/BUILD-PLAN.md P1, the events-to-politics link; kerala_sim.world.news).
# A hazard that fires in a native month becomes an event dict of the shape sentiment.step takes (grievance, approval,
# salience, target) and is passed to politics for `months` months, starting the month after it fired (A-PO-N1: one
# month's lag, since hazards and politics are drawn in the same month). Sizes are Claude's (A-PO-N2, weak), set against
# the canon's own news events: partition 0.15-0.20 religion, Hyderabad 0.20, Ayodhya 0.08, the Pope's decree 0.04, the
# Chinese revolution 0.03 land and wages, the devaluation -0.005 approval. News from imported (canon) months is never
# applied (A-PO-N3).
lag_months: 1
hazards:
  strike:          {months: 3, grievance: {wages: 0.04}, approval: -0.005, target: {class: [worker, labourer]}}
  general_strike:  {months: 3, grievance: {wages: 0.06, prices: 0.03}, approval: -0.01}
  firing:          {months: 6, grievance: {wages: 0.04}, approval: -0.02}
  land_clash:      {months: 3, grievance: {land: 0.05}, target: {class: [tenant, labourer], division: [malabar]}}
  jenmi:           {months: 3, grievance: {land: 0.03}, target: {division: [malabar]}}
  communal_minor:  {months: 2, grievance: {religion: 0.04}, target: {community: [muslim, savarna], division: [malabar, canara]}}
  communal_deadly: {months: 6, grievance: {religion: 0.10}, approval: -0.01, target: {community: [muslim, savarna]}}
  tamil:           {months: 3, grievance: {language: 0.06}, target: {language: [other], division: [travancore]}}
  kannada:         {months: 3, grievance: {language: 0.05}, target: {language: [other], division: [canara]}}
  epidemic:        {months: 3, approval: -0.015}
  landslide:       {months: 2, approval: -0.005}
  cyclone:         {months: 2, approval: -0.005}
  bank:            {months: 3, grievance: {prices: 0.03}, approval: -0.01}
# crown: none (a fired crown hazard is a proposal for the user, not news).
dated: []   # approved news for native months: {label: "YYYY-MM", months: n, grievance: {...}, approval: x, target: {...}, source: "..."}
```

## Files to write

### 1. `sim/kerala_sim/world/news.py`
```python
"""News into politics (sim/params/politics_news.yaml): fired hazards and dated news as politics event dicts with a
duration. A-PO-N1..3 (see the YAML)."""
PATH = paths.SIM / "params" / "politics_news.yaml"
EVENT_KEYS = ("grievance", "approval", "salience", "target")

def load(path: Path | None = None) -> dict:
    """Read and validate (utf-8). ValueError on: an unknown issue (politics.params.ISSUES), an unknown target key or
    value (COMMUNITIES, CLASSES, DIVS, ("malayalam", "other")), months < 1, a dated entry without label."""

def event_of(spec: dict) -> dict:
    """The politics event dict: {k: spec[k] for k in EVENT_KEYS if k in spec} (copy the nested dicts)."""

def from_hazards(outcomes: dict, cfg: dict, label: str) -> list[dict]:
    """For each hazard key in `outcomes` (in its order) that has a mapping in cfg["hazards"]:
    {"source": f"hazard:{key}:{label}", "event": event_of(mapping), "left": mapping["months"]}. `label` is the month
    the hazard fired."""

def dated_for(label: str, cfg: dict) -> list[dict]:
    """The same shape for every cfg["dated"] entry whose label == label (source f"dated:{label}:{i}")."""
```

### 2. Tests first (so you know what the adapter must do): `sim/tests/test_world_news.py`
Use a module-scoped fixture `runs` that builds two Worlds with `runner.make_world(seed=s)` (all engines, real params)
for s = 1950 and 1951 and runs each `"1947-08"` -> `"1950-12"` with `CanonSource()`. Copy the `restore_wpi_anchors`
autouse fixture from `tests/test_world_big.py`. (From T-0011's report: with seed 1950 no hazard fires in 1950; with
seed 1951 a smallpox epidemic fires in 1950-02. Check this in your runs and use what you see.)
```python
def test_load():                      # 13 hazard mappings; every key is a key of sim/params/hazards.yaml except crown
def test_load_rejects(tmp_path):      # unknown issue -> ValueError; unknown community -> ValueError; months 0 -> ValueError
def test_from_hazards():              # outcomes {"strike": {...}, "crown": {...}} -> one item, source "hazard:strike:1950-03",
                                      # left 3, event has grievance, approval and target and no "months"
def test_dated_for(tmp_path):         # a cfg with two dated entries, one for "1950-03": dated_for("1950-03") has 1 item
def test_import_unchanged(runs):      # for seed 1950: history events/draws/indicators for 1947-08..1949-12 equal the canon
                                      # records' exactly (as test_world_big.test_import_unchanged)
def test_no_news_from_canon(runs):    # 1950-01 indicator "news_active" == 0 for both seeds (canon 1949-12 had hazards fired)
def test_news_lag(runs):              # seed 1951: for the first 1950 month M with a fired hazard (non-crown), news_active
                                      # is 0 in M (unless older news is active) and >= 1 in the month after M
def test_news_moves_approval(runs):   # govt_approval_pct in 1950-12 differs between seed 1950 and seed 1951 (any amount);
                                      # print both values
def test_news_expires():              # unit test of the adapter's countdown (see step 3): an item with left 2 is passed in
                                      # two consecutive steps and gone in the third (test _active_news_tick directly)
def test_dated_news_applied(tmp_path):  # a tmp politics_news.yaml copy with dated [{label: "1950-03", months: 2,
                                      # approval: -0.05, source: test}] and Politics.NEWS_PATH set to it (monkeypatch):
                                      # run seed 1950 to 1950-06: approval in 1950-04 is lower than in the plain seed-1950
                                      # run (the dated item acts in its own month, no lag: dated news is known in advance)
def test_save_load_news(tmp_path):    # Politics adapter: save then load keeps the active news list
```

### 3. `sim/kerala_sim/world/engines/politics.py` (these changes only)
- Class attribute `NEWS_PATH = None` (None = `news.PATH`); add `"~hazards.outcomes"` to `reads`.
- `__init__`: `self.news_active: list[dict] = []`, `self._news_cfg = None`, `self._last_was_import = False`.
- `load_canon`: at the end set `self._last_was_import = True` (nothing else changes there).
- A helper method:
  ```python
  def _active_news_tick(self) -> list[dict]:
      """Events to pass this month: the event of every active item; then decrement `left` and drop items at 0."""
  ```
- In `step`, before building `inp`:
  ```python
  if self._news_cfg is None:
      self._news_cfg = news.load(self.NEWS_PATH)
  if not self._last_was_import:
      try:
          lagged = world.get("~hazards.outcomes", self.key) or {}
      except KeyError:
          lagged = {}
      self.news_active += news.from_hazards(lagged, self._news_cfg, prev_label(tick.label))
  self._last_was_import = False
  self.news_active += news.dated_for(tick.label, self._news_cfg)
  events = self._active_news_tick()
  ```
  and pass `"events": events` instead of `[]` in `inp`. Add the indicator `"news_active": len(events)` (the number
  of news items passed this month). Add `"A-PO-N1", "A-PO-N2", "A-PO-N3"` to the Result's `assumptions` (create the
  list if the Result has none).
- `save`/`load`: write and read `self.news_active` as `news_active.json` next to the other files.
- Nothing else in the file changes (do not touch the election code: T-0016 changes it next).

## Done when
- All new tests pass; the full suite passes (195 + 11 = 206; report the number); `test_world_big.py` unchanged and
  passing.
- `..\.venv\Scripts\python.exe -m kerala_sim.world run 1947-08 1950-12 --seed 1951 --tag news-smoke --no-log`
  completes. In the report paste, for seeds 1950 and 1951 (run both), the 1950 monthly govt_approval_pct and
  news_active, and the hazards that fired. Not canon: write nothing into `timeline/`, `wiki/`, `state/`.
- `git -C C:\Users\anant\kerala-agy\wt\T-0015 diff --stat main` lists only Scope files (plus report and status line).

## Checks to run (from `C:\Users\anant\kerala-agy\wt\T-0015\sim`)
- `..\.venv\Scripts\python.exe -m pytest tests\test_world_news.py -q -p no:cacheprovider`
- `..\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`
- the smoke runs above; `git -C C:\Users\anant\kerala-agy\wt\T-0015 status --short`

## Context to read first (only these)
- `sim/kerala_sim/world/engines/politics.py`, `world/engines/hazards.py`, `world/state.py` (`get`, lag),
  `world/runner.py`
- `sim/kerala_sim/politics/sentiment.py` lines 40-150 (read-only), `politics/params.py` lines 1-20 (read-only)
- `sim/params/hazards.yaml`; `sim/tests/test_world_big.py`

## Review
Merged 2026-10-22 by Claude. To spec; 11 tests; 206 pass on main. News from imported months is skipped and the one-month lag
works. Finding: the effect is small. A smallpox outbreak with 770 deaths moves approval by about 0.1 points (37.2 against
37.3), because the politics engine moves approval only about 2.4% of the way to its target each month (A-PO-S1,
approval_rho 0.75 a year) and an event shifts the target only while it is active. That is the engine's calibrated
behaviour, the same as in the canon months, so it was not tuned. Whether hazard news should be stronger or last longer
(A-PO-N2) is a question for the user before long native runs.
