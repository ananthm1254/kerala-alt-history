status: reviewed (merged 2026-11-13)
runner: one Sonnet worker (subagent, worktree `C:\Users\anant\kerala-oc\T-0117`, branch `sn/T-0117` from local main); Haiku `scout` for mechanical loaders
created: 2026-11-13 by Claude

# T-0117: D17 phase W0: the world record

## Goal
Build the store of what really happened in the world from 1956 to now, as `sim/design/D17-world-deviation.md` section
4.1 sets out (read sections 1, 3, 4.1, 8 and 10 only; about 120 lines). It is data and a read-only reader. **No engine
reads it yet and no number of any run changes.** It is the base every later phase (W1 to W7) stands on, and its
coverage report shows how much of the rest is worth building.

## Rules
- **Nothing in a run changes.** No edit under `sim/kerala_sim/world/` or `sim/kerala_sim/econ/`, no param, no engine
  wiring. The full suite must give the same result before and after.
- **Never invent a real-world figure.** A value comes from a downloaded file or it is absent. Gaps stay gaps.
- **Every dataset gets a row in `sim/data/SOURCES.md`**: URL, what it holds, date accessed, licence as stated on its
  own page, where the raw file is.
- **Licence first.** The project's use is personal and non-commercial. If a licence forbids that, or cannot be found,
  do not download: list the dataset in the report under "blocked" and go on.
- Raw files go to `sim/data/raw/world/<dataset>/`, which is added to `.gitignore`. Built tables above 10 MB are also
  ignored and rebuilt by their loader; smaller ones are committed.
- Canon is the user's: no change to `timeline/`, `wiki/`, `canon/` or `state/`.
- Output through `| tail` or `| head`. Do not print a dataset. Do not read a PDF in full.
- Full suite, in parallel, never single-core: `cd sim; pytest tests -q -n auto --dist loadgroup` (about 4 minutes).
  Run it once before any change and record the failures as the baseline.
- Commit on the branch after each step. Push nothing.
- Stop and report at about 150k context, with what is done and what is left.

## Scope (the only files you may create or change)
- `sim/data/build_world_*.py`
- `sim/data/world/`
- `sim/data/raw/world/`
- `sim/data/SOURCES.md`
- `sim/kerala_sim/worldrecord.py`
- `sim/tests/test_world_record.py`
- `.gitignore`
- `collab/reports/T-0117.md`

## Steps
1. **Licence and coverage check.** For each dataset below, open its own page and record licence, years, countries,
   file format and size in `sim/data/world/COVERAGE.md`. The research note `research/world-sim-prior-art.md` section 7
   has the links; it was written from search summaries, so check each claim.
   - Bilateral trade: CEPII TRADHIST; CEPII Gravity; IMF direction of trade for the years after TRADHIST ends.
   - Country series: Global Macro Database; UN World Population Prospects; V-Dem; Archigos.
   - Prices: David Jacks's commodity prices. Say which of pepper, tea, rubber, coconut oil, copra, cashew, coffee and
     cardamom it holds.
   - People: the World Bank bilateral migrant stocks 1960-2000 (Özden, Parsons, Schiff and Walmsley).
   - Votes: Voeten's UN General Assembly roll calls.
   - Also look once at International Futures (Pardee Center): its historical start year and whether its data can be
     exported. Record the answer only.
2. **Tables** in `sim/data/world/`, tidy and long, one loader per dataset after the pattern of
   `sim/data/build_econ_pwt.py` (docstring with the source, the command, the licence):
   - `country.csv`: code, name, valid_from, valid_to, predecessor, successor. Cover the USSR, Yugoslavia,
     Czechoslovakia, Pakistan and Bangladesh, Germany, Yemen, Vietnam, the Gulf emirates before 1971, Malaya, Malaysia
     and Singapore, Ceylon and Sri Lanka, Burma and Myanmar.
   - `country_year`: country, year, series, value, unit, source. All countries, 1950 to the latest year. Series:
     population, GDP, income per head, prices, exchange rate, exports, imports, reserves, budget balance where they
     exist; regime type and leader. Reuse the tables already in `sim/data/processed/econ/` (Maddison, PWT, WDI, IMF)
     widened to every country their raw files hold, before fetching anything new.
   - `price_month`: good, market, month, value, unit, source. The Pink Sheet rows in hand, the 1948-60 manual files
     as they are, and Jacks's series where they add a good or years (annual rows carry a blank month).
   - `trade_year`: exporter, importer, year, value, unit, source.
   - `people_flows`: origin, destination, year, kind (stock or flow), value, source.
   - `votes`: body, vote id, date, country, vote, source.
   - `event.csv`: id, date, place, kind, actors, title, source, fate, depends_on. Fill it **by a script** from
     `sim/calendar/real/*.csv` and `sim/data/india_policies.csv`. Those files stay where they are and stay the source;
     `fate` and `depends_on` are left blank (phase W5 fills them).
3. **Reader** `sim/kerala_sim/worldrecord.py`, read-only and cached: `series(country, name)`, `countries(year)`,
   `price(good, market)`, `trade(year)`, `flows(year)`, `events(month)`. It maps a code to the country valid in that
   year. Nothing imports it yet.
4. **Tests** `sim/tests/test_world_record.py`: each table's columns and key uniqueness; no country row outside its
   valid dates; values for India and Ceylon equal the same series in `processed/econ/`; `event.csv` has exactly one
   row per source row; the reader's country mapping for 1960, 1975 and 1995. Tests that need an ignored table skip
   when it is absent.
5. **First measurement for D17's 5% rule.** From the tables, India's share of world exports (or of world output where
   exports are missing) of pepper, cardamom, cashew, coir, tea, natural rubber, coconut oil and copra, by decade from
   the earliest year the data allow. A table in the report, with the source of each cell. No conclusion about Kerala
   is drawn here; phase W1 supplies Kerala's part of India's figure.
6. **Report** `collab/reports/T-0117.md`: the baseline and final test counts; per table the countries and years filled
   for 1956 to 2025 and the largest gaps; datasets blocked and why; what the licence check changed from the research
   note; the step 5 table; anything in D17 section 4.1 that turned out wrong.

## Done when
- Every table of step 2 exists with its loader, or is listed as blocked with the reason.
- The suite's result equals the baseline plus the new tests.
- `COVERAGE.md`, the `SOURCES.md` rows and the report are written.

## Checks to run
- `cd sim; pytest tests/test_world_record.py -q | tail -5` must pass
- `cd sim; pytest tests -q -n auto --dist loadgroup | tail -5` must equal the baseline plus the new tests

## Context to read first
- `sim/design/D17-world-deviation.md` sections 1, 3, 4.1, 8, 10
- `research/world-sim-prior-art.md` section 7
- `sim/data/build_econ_pwt.py` and the first 12 lines of `sim/data/SOURCES.md`

## Review
<!-- Claude fills this in: merged / rejected and why -->

**Reviewed by Claude, 2026-11-13: merged** (merge commit f8a5167, branch `sn/T-0117`, last worker commit e7c16a1).
- Scope kept: 19 files, all inside the task's list. Tests: the worker's full suite gave the baseline plus 15 new
  tests (1 old failure, `test_calendar.py::test_eligibility_follows_memberships`); Claude re-ran
  `tests/test_world_record.py` (15 pass where the big tables exist; 7 pass and 8 skip in the main checkout, where
  they are absent). The full suite was not re-run at review.
- **Fault found and fixed at review: the bilateral trade values are in British pounds, not US dollars.** The worker
  labelled TRADHIST flows "current US$" after a check on 1985 alone, when the pound stood near 1.30 dollars. India's
  summed exports times the dollar rate of the pound are 1.05 to 1.22 times India's known exports in eight years from
  1956 to 2010; read as dollars the ratio swings from 0.38 to 0.94. CEPII's page says "nominal values were all converted
  to the British pound sterling". Fixed: the loader's unit and docstring, the test (now six years, and asserts the
  unit), a note in the worker's report, and the unit column of the built table in the worktree.
- Spot values that agree with what Claude knows: India's population in 1961 and 2011 (UN), India's exports to Britain
  in 1956, 1970, 1990 and 2010 (as pounds), the successor-state dates in `country.csv`, 315 events for 315 source rows.
- **Not built or blocked** (worker's report, section "blocked"): `votes` (Voeten's file no longer has roll calls; its
  ideal points are in `country_year` as `unga_ideal_point`); regime type and leader (V-Dem needs a form with an
  email; Archigos states no licence); Jacks's prices (page gone, the archive needs a login); the Global Macro
  Database (its terms allow academic, teaching and non-profit use only: the user's call); bilateral migrant stocks
  1960-2000 (no file, only an online query; `people_flows` starts in 1990); bilateral trade after 2014 (only
  India's and Ceylon's exports to 16 partners).
- **Hazards for whoever reads the tables:**
  - `trade_year` holds pounds to 2014 and US dollars after: convert before joining;
  - `country_year` series `pop` holds two units (Maddison in thousands, PWT in millions): pick by `source`; the
    UN series is `TPopulation1July`;
  - `price_month` has annual rows with a blank month; pepper stops in 1954, copra in 1960, cardamom has none;
  - new states' series are backcast to their territory before they existed (`territory_pre` = 1);
  - 39 `country` codes are not in CEPII's list and their dates are unchecked.
- **Where the data are:** the raw downloads (368 MB) and the two ignored tables (`country_year.csv` 36 MB,
  `trade_year.csv` 99 MB) are in the worktree `C:/Users/anant/kerala-oc/T-0117/sim/data/` only. They were not
  copied into the main checkout, which is inside OneDrive. The worktree is kept for that reason.
