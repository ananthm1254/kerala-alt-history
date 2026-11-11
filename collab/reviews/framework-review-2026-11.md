# Framework review, November 2026

*Written 2026-11-11 by Claude at the user's request: review the whole framework (engines, event creation, the proposal
and the other stages of the year cycle), find token savings, find what can be made more robust or better connected,
and say whether a redesign is needed. State of the project at the review: 1955 approved, T-0090 and T-0093 open, the
1956 kickoff next.*

**Status: proposals only.** Nothing in the engines, canon, runs, skills or state was changed by this review. The only
additions are this file, the check script beside it (`framework-review-2026-11/check_econ_rebuild.py`) and pointer
lines in `state/world-state.md`. Every item below is for the user to accept, change or drop. Items that touch canon
numbers are marked **canon**.

## 1. How to read this

- Section 2 is the short list: what I would do, in what order.
- Section 3 is one finding that affects approved numbers and should be decided before the 1956 kickoff.
- Sections 4 to 8 hold the proposals, grouped: tokens (T), robustness (R), connections between engines (X), events and
  the proposal stage (E), pages and wiki (P).
- Section 9 answers the redesign question (D).
- Section 10 says how the review was done and what was and was not verified.

Each proposal has an id, the evidence, the change, a size, and whether the user has something to decide.
Sizes: **S** = under half a session, inline. **M** = one build task or one session. **L** = several sessions.

## 2. The short list

| Order | Id | What | Size | Why first |
|---|---|---|---|---|
| 1 | R1 | Fix the econ model's rebuild after a load (it loses earlier years' population inputs) | S to M | It biases each year's published growth and the base of the next year. **canon** decision inside |
| 2 | X3 | A standard impact check for any engine change (same seeds, with and without the change, a table by engine) | M | The economy changes of 1956 (A-EC-G4 to G7, T-0093) were checked on the standalone model and one vote share; a year runs in 6 seconds, so the check is cheap |
| 3 | T6, T7 | Turn the run-review and page-review checklists into commands | M | The largest recurring token cost is Claude doing by hand what a script can report |
| 4 | T1 to T4 | Split the four big memory files into current and archive | S each | About 100k tokens are loaded to find about 10k of current content |
| 5 | R2, R3 | A cross-year reload test, and enforcement of declared reads | M | The same class of bug has now appeared four times (A-NG6, A-EC-G5b, T-0054, R1) |
| 6 | E1, E2 | One file per year for event specifications; a machine-readable fate table for real events | M | The same event is written in up to five files today |
| 7 | X1 | An indicator manifest and one canonical source per measure | M | Poverty, reserves, exports, unemployment and population each have two sources |
| 8 | R7, R8 | Test tiers, a test config, a setup script that works outside the Windows machine | S | 8 parity tests fail off Windows; the documented test command needs a package that `requirements.txt` lacks |
| 9 | D4, D5 | Decide the replay policy for approved years, and a fast path for quiet years | decision | Sets how much the code and the cycle grow with each simulated year |

My overall judgement: **no ground-up redesign is needed.** The World core (contract, phases, event bus, ledger,
steering files, snapshots, diff) is sound and well tested. The weak parts are around it: state that lives outside
the saved World, checks that are done by reading, and project memory that only grows. Section 9 gives the three
structural changes I would make and two decisions on pace.

## 3. R1: the econ model loses earlier years' population inputs after every load (**canon**)

### What happens
- The annual econ model is not saved with the World. `EconAnnual.load` sets `model = None`, and the model is rebuilt
  at the next January by re-running from 1948 (`sim/kerala_sim/world/engines/econ.py`, `load` and `_ensure_model`).
- From 1952 the World's demography supplies the model's population, participation rate and literacy for the year
  being planned (`_labour_from_demography`, T-0051 item 7). These values are kept in `model.ext_labour[year]`, on the
  model object only.
- Each year starts from a loaded `world_approved`. So in January of year Y the rebuilt model runs 1952 to Y-1 on
  econ's **own** population path, and only year Y on demography's. Year Y's growth is then measured from an own-path
  base to a demography-path year.
- Demography's population is below econ's own path (19,457 k against 19,551 k in 1955), so each year carries a
  downward jump. The docstring describes a single "handover jump" in 1952. The rebuild repeats it every year.

### Measured (script: `collab/reviews/framework-review-2026-11/check_econ_rebuild.py`, read-only)
| Year | Approved real growth | Rebuilt today (what January 1956 will use as history) | Consistent history (past inputs replayed) | Approved GDP, Rs crore | Rebuilt today |
|---|---|---|---|---|---|
| 1952 | 1.27% | 1.72% | 1.27% | 512.06 | 514.20 |
| 1953 | 1.42% | 1.68% | 1.84% | 505.65 | 506.83 |
| 1954 | 2.62% | 2.73% | 2.86% | 527.06 | 527.55 |
| 1955 | 1.60% | 1.64% | 1.70% | 540.90 | 541.04 |

- Published growth is below the consistent figure by 0.42 points (1953), 0.24 (1954) and 0.10 (1955). 1952 is the
  intended one-time handover.
- The base year is not the approved one: January 1956 would measure growth from a 1955 with GDP 541.04, poverty 43.50%
  and unemployment 5.27%, against the approved 540.90, 43.17% and 5.20%.
- These sizes are the same order as effects that were tuned on purpose: A-EC-G7 was built to remove 0.1% of GDP and
  0.3 to 0.6 poverty points; A-EC-G3 added 0.010 of TFP growth to lift a trend that this artefact was partly
  lowering.
- The same biased growth is what the politics engine reads (`econ.politics_inputs`), so it reached approval too.
- The gap between the two population paths is closing (0.80%, 0.65%, 0.48%) because the simulated population grows
  faster (A-DM-G1). It will cross zero within a few years and then widen the other way, at which point the artefact
  would raise published growth instead. I have not projected the size.

### Why the tests did not catch it
`tests/test_world_resume.py` saves and reloads inside 1952 (January to June, then July to December). The rebuild only
happens at the first January after a load, so a same-year resume never meets it. The same holds for the earlier bugs
of this class: A-NG6 (a menu's effects lost on load) and A-EC-G5b (crop ratios lost on load) were found by reading
results, not by a test.

### Proposal
1. **Fix (S to M).** Save what the rebuild needs. Either:
   - (a) save `ext_labour` for every year beside `crop_ratio.json` and replay it on rebuild (small, same pattern as
     A-EC-G5b); or
   - (b) save the model's state arrays with the World so no rebuild is needed (larger, removes the whole class for
     econ; see D1).
   I recommend (a) now and (b) under D1.
2. **Test (S).** A cross-year reload test: for each approved year, load its `world_approved`, make the next January's
   plan, and assert that the rebuilt year equals the saved `econ.year`. This is the script's check as a test.
3. **Decisions for the user (canon).**
   - The approved 1953 to 1955 growth figures: leave them as approved with a dated note on the year pages
     (recommended, as with A-EC-G1), or restate them.
   - Start the fix at 1956 (recommended). Then recheck the 1956 to 1961 trend that A-EC-G4 fitted on the standalone
     model, because the standalone model has no demography handover and the World does.
   - Log it as an assumption (suggested id A-EC-G8) in `sim/ENGINES.md`.

### A second thing the script shows (to check, not verified as a fault)
The literacy the econ model receives from demography **falls**: 0.4555 (1952), 0.4526, 0.4488, 0.4451 (1955), while
econ's own path rises (0.4555 to 0.4597) and the adult-literacy indicator rises to 63.1%. The formula keeps econ's
level and adds the change in demography's "any schooling" share among the ages its education table covers
(`_labour_from_demography`). A falling share may be an age-composition effect (large young cohorts) and not a fall
in schooling. Since literacy feeds productivity, this would hold growth down and is worth a look together with R1
before the 1956 refit.

## 4. Token optimisation (T)

Measured sizes are in bytes; about 4 bytes make a token.

### T1. Split `state/world-state.md` (S)
- **Evidence:** 78 KB. The current section, "State at 1 January 1956", is 6.3 KB (8%). The rest: 18 older "State at"
  snapshots (52 KB), a dated tooling log (13 KB), and the 1757 baseline sections (4.6 KB).
- **Change:** keep the header, a ten-line tooling pointer list and the current section. Move the older snapshots to
  `state/archive/world-state-history.md` and the tooling log to `state/tooling-log.md`. In skill `year-approve`
  step 9, "add above the previous one" becomes "replace the current section; append the old one to the history file".
- **Saving:** about 17k tokens for every session that reads the file.

### T2. Give decisions ids and split `state/decisions.md` (S to M)
- **Evidence:** 93 KB, one table of 162 rows with no ids and no index. Single rows reach 1.9 KB. Rows repeat text
  that is also in the year page and in `sim/ENGINES.md`.
- **Change:** one file per simulated year (`state/decisions/1955.md`) plus `state/decisions/INDEX.md` with one line
  per decision: id, date, by, fifteen words, where recorded. New rows get an id (`DEC-0163`). Pages and steering
  files cite the id.
- **Saving:** about 20k tokens a session; and a decision can be found by grep on its id.

### T3. Make the assumption register data (M)
- **Evidence:** `sim/ENGINES.md` is 203 KB (about 52k tokens). The assumption register is 98 KB: 378 rows, columns
  Id, Assumption, Where, no status column. Single rows reach 4.4 KB. Whether an item is open is only in its prose:
  A-EC-G4 still reads "fix before 1956" though it was built on 2026-11-04. The cycle's first step says "check that no
  open A- item blocks the year", which today means reading the file.
- **Change:** `sim/assumptions.yaml` (or CSV): id, engine, status (`open`, `built`, `superseded`, `accepted`), from
  which model year, value, range, source, a short text, a link to the long note. `python tools/assumption.py A-EC-G5`
  prints one; `--open` lists the open ones; `--engine econ` lists an engine's. Long notes stay as files under
  `sim/design/notes/`. The build sections at the end of `ENGINES.md` (1952 to 1955 builds) move to `sim/design/builds/`.
- **Saving:** the kickoff check becomes one command; reads drop from 52k tokens to a few hundred.

### T4. Archive closed rows of the board and the run log (S)
- **Evidence:** `collab/BOARD.md` is 20 KB, 79 rows, 2 of them open; rows reach 2.5 KB. `sim/runs/LOG.md` is 41 KB.
  `state/storylines.md` has 55 open rows, many from the 1700s and 1800s with a "next" that is long past.
- **Change:** the board keeps open and in-review tasks; closed rows move to `collab/BOARD-archive.md`. The run log is
  split by simulated year. Storylines before 1947 move to an archive, and each open storyline gets a `next_check:`
  year so the proposal can list the due ones without reading all of them.

### T5. One way to call Python and the tests (S)
- **Evidence:** the skills, `AGENTS.md` and `ENGINES.md` name `../.venv/Scripts/python`; two notes name
  `.venv/Scripts/python`; `AGENTS.md` names an absolute Windows path. A cloud session has none of these and spends
  turns finding out. The stated test time is "about 3 minutes" in one place and "about 5" in another (measured here:
  6 min 52 s on 4 cores).
- **Change:** a small wrapper `tools/ksim` (and `tools/ksim.cmd`) that finds the interpreter, sets `PYTHONPATH` and
  runs the World commands and the tests. Documents name only the wrapper.

### T6. Automate the run review (M)
- **Evidence:** skill `run-review` is a nine-point checklist done by reading digests and indicators.
  `sim/params/checks.yaml` has nine rules. The one registry rule is skipped in the 1955 run ("registry has no death
  dates; rule skipped"), so the dead-member fault of 1953 (A-LG-D2, A-J1i) still has no automated check.
  `world/propose.py` says "No plausibility envelopes exist yet (sim/params/envelopes.yaml is not built)".
- **Change:** extend `world check` so it writes a `review.md` of findings. Mechanical items:
  1. names of the dead (from the run's own `politics/politicians.csv` and the people engine) in any later event;
  2. December to January level jumps against the previous approved run;
  3. columns that are constant, empty or at a known default (45 of 168 indicator columns do not move in 1955; 12 are
     annual by design, 33 are monthly and flat, and nothing says which of those are intended);
  4. each indicator against the kickoff ensemble's 5th to 95th band;
  5. every menu outcome with effects has its fact in `effects.facts` (A-NG6);
  6. every fallback that fired (see R4);
  7. hidden items in any public record (see X7);
  8. the coupling counts (see X2).
  Claude then reads the findings and does the judgement items only (plausibility against India and Ceylon, canon
  questions).
- **Saving:** most of a review pass, each rerun. In 1953 there were three reruns.

### T7. Automate the page review (S to M)
- **Evidence:** skill `month-pages` step 5 is a manual list of greps. A scan of the approved 1952 to 1955 month pages
  found 10 lines with meta phrasing outside "Draws and decisions" (mostly "the run's …"), and 59 lines in wiki pages
  ("the user" 18, "seed" 16, "the run" 14, "the engine" 9).
- **Change:** `tools/page_lint.py YYYY`: meta phrases, hidden terms, dead names after death, front matter parse and
  status vocabulary, every `(S: run, Mon)` figure that can be matched to the digest, links against wiki titles and
  the brief's Act titles. Run by the writer before it reports and by Claude after.

### T8. One command for the mechanical part of approval (M)
- **Evidence:** skill `year-approve` has eleven steps; steps 2, 3, 4, 5, 6, 7 and most of 8 are mechanical edits
  and commands.
- **Change:** `tools/approve_year.py YYYY --date … --note "…"` does the status flips, the phrase changes, `world
  approve`, the seating of by-election winners, the load check, the indicator rows and the registry views (R10).
  It prints what is left for Claude: the decision row, the storylines, and the prose of "State at 1 January".
  A skeleton of that section can be generated from the run (government, seats, budget, economy, population).

### T9. Finish the generated proposal (M)
- **Evidence:** `world propose` writes bands and scheduled items. Its sections 2, 4 and 6 are stubs ("After phase
  C"), and it says real dated events are "not yet built into the proposal".
- **Change:** with E2 (the fate table) and T6 item 4 (envelopes), sections A ("what the ensembles show") and H
  ("scheduled events that need no decision") of the proposal are generated and pasted. Claude writes the decisions.

### T10. Draft month pages from the digest by script, then polish (M; a trade-off)
- **Evidence:** the digests are already structured (5.5 to 13 KB a month, about 95 KB a year) and the brief is 16 KB.
  Sonnet writers turn them into pages of 5 to 11 KB. Most bullets are an `(S: run, Mon)` item restated.
- **Change:** `tools/month_draft.py` renders every simulated item into its page section with the citation in place.
  A writer then adds the lead, the real-world items and the prose links, and may reword. Fewer invented details
  and less review.
- **Cost:** flatter prose if the polish step is skipped. Try it on one quiet year before deciding.

### T11. A decision digest at the top of each research file (S)
- **Evidence:** `research/real/YYYY.md` is 29 to 80 KB and Claude reads it whole to write the proposal.
- **Change:** the researcher's brief asks for a first section of at most 4 KB: the fate table (E2), the open
  questions, the weak lines. Claude reads that and opens a month section only when a decision needs it.

### T12. Repository weight (S to M; not tokens, but clone time and the cloud disk)
- **Evidence:** `sim/runs` is 171 MB in 1,777 tracked files; `.git` is 84 MB.
  - 7 `_archive_*` runs, 58 MB, all tracked.
  - Each steering run holds `world/` and `world_approved/` (in the 1955 run they differ in 4 files); 35 MB of
    approved Worlds.
  - Two 5 MB `ensemble.csv` files for 1953 (the kickoff and its `_baht` variant).
  - Roughly 30 to 45 MB is added per simulated year, more with each rerun. At this rate 2026 is several GB.
- **Change:** a retention rule:
  - archives keep `summary.md`, `indicators.csv`, `proposals.json` and `inputs.yaml` in git; the rest stays local;
  - after approval `world/` is dropped or stored as the 4 differing files;
  - ensembles are stored compressed (parquet or `npz`);
  - approved Worlds older than the last two years move to git tags or release assets (see D4).

## 5. Robustness (R)

### R1. The econ rebuild: section 3.

### R2. State that lives outside the saved World (M)
- **Evidence:**
  - `World.save` writes only values that are plain JSON and **silently skips** the rest (`_extract_plain`). `econ.plan`
    (a `PlanView`) is dropped this way and re-made after a load.
  - Engines keep state on their objects and each writes its own `save` and `load`.
  - The record so far: T-0051 (the lag store not saved), T-0054 (a dropped `None` made a resumed run differ), A-NG6
    (a carried menu lost its effects), A-EC-G5b (crop ratios lost), and R1.
- **Change:**
  1. In `World.save`, a non-plain value is an error unless its path is listed in `params/schema.yaml` as
     `rebuilt_on_load`, with the engine that rebuilds it.
  2. The cross-year reload test of section 3, generalised: run the last approved year to December, save, load, run
     January and February of the next year; compare with the same months run without the save. Add it to the
     kickoff checks, since each new year adds state.

### R3. Declared reads are not enforced (M)
- **Evidence:**
  - `World.get(path, reader)` checks shadow leaks but not that `path` is in the reader's `reads`.
  - About 44 places reach into another engine's object through `world.by_key[...]` (econ 12, politics 9, government
    5, demography 4). Examples:
    - `households`, `labour` and `money_v2` call `econ.plan_view(...)`;
    - `econ` reads demography's arrays and calls its private `_setup_state(..., early=True)`, which changes it;
    - `government` reads the politics, legislature, labour and foreign objects;
    - `identity` and `rbk` declare `reads = ()` and read other engines.
  - Some declared reads are not used (`community` and `government` declare `~politics.approval` and never read it).
  - So the coupling report (X2) under-counts, and the engine order cannot be checked from the declarations.
- **Change:** enforce `reads` in `World.get` (an error in tests, a logged warning in runs at first). A test that
  fails on a `by_key` reach-in outside an allow-list, with the list shrinking as each is replaced by a published
  path. New engines get no entry in the list.

### R4. Fallbacks that hide a failure (S to M)
- **Evidence:** 23 `except Exception` blocks in the World code turn a failure into a default. Examples the scouts
  listed: the wage floor is skipped (`labour.py`), the budget is not applied (`legislature.py`), the covert-law term
  becomes 0.0 (`politics.py`), an identity axis drops to zero (`identity.py`), the ration share is left unchanged
  (`agriculture.py`). Run-review item 5 ("sudden fallbacks: a 0.98 default, a constant across years") hunts these
  by eye; A-RG13 was one.
- **Change:** narrow each `except` to the errors expected, and record each fallback as a draw of kind `fallback` in
  the month record (engine, path, default used). `world check` lists them (T6 item 6). A fallback in a canon run is
  then a finding, not a surprise.

### R5. Year gates (M, with decision D4)
- **Evidence:**
  - 62 comparisons against a literal year or month label in the World code, and 87 `_from` lines in the parameter
    files.
  - Year-named files: `politics_1955.yaml`, `legislature_1955.yaml`, `news_1953.yaml` to `news_1955.yaml`.
  - A year-named function: `_digest_1954` in `gate_c.py`.
  - Each approved year adds gates so that earlier years replay unchanged.
- **Change:** one registry, `sim/params/switches.yaml`: id, from, the assumption or decision behind it, a line of
  text. Code asks `world.switch("A-EC-G5", tick)`. A test fails on a literal year in engine code that is not in the
  registry. This makes the gates visible in one place and makes decision D4 of section 9 (retire old gates) possible.

### R6. Draws that do not vary across the ensemble (S)
- **Evidence:** the population engine seeds its yearly climate draw with `np.random.default_rng(y)`, the society
  engine with `default_rng(y * 10 + 7)`, and the sport engine with fixed constants. All 30 kickoff seeds therefore
  share these draws. A-EC-G5 noted the same for annual growth before T-0091. Bands in the proposal understate the
  spread of anything these feed.
- **Change:** from 1956, take these streams from `world.streams` (keyed, so no other engine's draws move). The canon
  seed's draws change from 1956 only.

### R7. Tests (S to M)
- **Evidence:**
  - 999 tests, no `pytest.ini`, no markers for slow tests, no CI.
  - `requirements.txt` has no `pytest-xdist`, which the documented command needs.
  - The world-state lists two failures that are tolerated ("old test-fixture failures", one "intermittent").
  - Off the Windows machine (Linux, Python 3.13) 10 fail. The 8 extra are 1947 to 1951 parity tests that differ in
    the last digit of a float (`cpi_kerala` 295.39516887702297 against 295.3951688770229). The 1955 steering run
    itself reproduces exactly here (section 10).
  - `test_world_steer.py::test_run_1951_parity` fails when run alone with a missing file (`budget_1124.json` under
    the temporary runs folder), so it depends on test order or a warmed cache.
  - Econ golden values are "refreshed" with each economy change (`econ_advance_1949_1960.npz`, twice in two days).
- **Change:**
  1. `pytest.ini` with markers `fast`, `parity`, `slow`; `tools/ksim test` runs `fast` (target under a minute) and
     `tools/ksim test --all` the rest. Rule: `fast` after any inline edit, all before a commit that touches code.
  2. Fix or mark `xfail` with a reason the two known failures, so "the suite passes" is true again.
  3. Legacy parity tests compare floats to a relative 1e-9 and discrete outcomes exactly.
  4. Fixture refreshes go through one script that prints which fields and years moved and by how much; the output is
     pasted in the commit message. A refresh that moves a year before the change's start year then shows.
  5. Add `pytest-xdist`. A GitHub Action that runs the suite on push would check merges from other agents
     (opencode, Antigravity) without spending session tokens.

### R8. Work outside the Windows machine (S)
- **Evidence:**
  - This review ran in a cloud session with no interpreter environment set up; packages had to be installed by hand.
  - Monthly snapshots are not committed (by design), so `rollback` and the by-election scripts, which read "the May
    snapshot", cannot run from a fresh clone.
  - `tools/agy_dispatch.py`, `constitution_pdf.py` and `emblem.py` have Windows paths in code.
- **Change:** a setup script or a SessionStart hook that installs `requirements.txt`; a documented way to regenerate
  a run's snapshots (re-run into a temporary runs root and compare `months.json`, which takes seconds); record the
  platform and package versions in each run's `inputs.yaml`. Decide whether cloud sessions may produce canon runs:
  the 1955 run matched here, so the answer can be yes with the comparison as the guard.

### R9. The cycle's state is read from prose (S)
- **Evidence:**
  - `tools/year_status.py` decides phases from strings in `_year.md` ("Year proposal YYYY, part 1", a regular
    expression for "Approved … by the user").
  - `timeline/1955/_year.md` still has `status: proposed` and an empty `summary`, though the year is approved.
  - The twelve 1950 month pages are still `status: draft`.
  - Four year pages have free-text statuses such as "approved (part 1 and the month batch)".
- **Change:** `timeline/YYYY/_cycle.yaml`, written by the tools: phase, dates, run ids, archives, decision ids.
  `year_status` reads it. The page lint (T7) enforces a fixed status vocabulary. The user decides what to do with
  the 1950 months (approve them, or leave a note that they are accepted as drafted).

### R10. Registries are kept by hand and lag (M)
- **Evidence:** the headers of `offices.yaml`, `memberships.yaml` and `foreign_relations.yaml` say "caught up to
  1 January 1954"; `records.yaml` and `stories.yaml` are at 1955. `world check` cannot use the offices registry.
- **Change:** generate the registries from the approved World at approval (the politicians roster, the legislature
  and cabinet state, the sport state, the negotiations outcomes). They become views that are always current, and
  the dead-name check has its data.

## 6. Connections between engines (X)

### X1. Two sources for one measure (M)
- **Evidence:**

  | Measure | Source 1 | Source 2 | Seen in |
  |---|---|---|---|
  | Poverty | annual econ model: 43.2% (1955), on the year page | households engine, monthly: 39.7% (Jan), 57.0% (Jun), 40.4% (Dec) | `indicators.csv`, `year_annual.py` |
  | Reserves and cover | econ's external block and its peg rule (changed by A-EC-G7) | the RBK ledger: Rs 51.8 crore, 7.5 months; the government agent reads this one | A-EC-G7; T-0093 will merge them |
  | Export values | annual accounts | the commodities engine's monthly values, which "disagree" | A-EC-G6 |
  | Unemployment | econ model: 5.2% | labour engine: 4.6% (December) | A-LB-12 |
  | Population and vital rates | population engine | demography engine (`demog_*`) | skill `year-annual`, "don't mix" |
  | Growth | `econ_growth_per_head`, which is total growth and is still written in 1955 | `politics_growth_per_head` | A-EC-G1 |

- **Change:** `sim/params/indicators.yaml`, a manifest: name, unit, definition, owner, cadence, whether pages may
  quote it, whether it is expected to be constant. One source per measure is marked canonical; the other is renamed
  as a model-internal figure or fed from the first. `agree` rules in `checks.yaml` for each pair that remains. The
  misnamed column is renamed from 1956. T-0093 is the right pattern for reserves; poverty and exports need the same.

### X2. The interaction matrix is out of date (M)
- **Evidence** (`world check --coupling` on the 1955 run):
  - 82 rows: 40 `exists`, 13 `partial`, 29 `missing`.
  - 51 declared reads have no matrix row. These are mostly the links built since phase C, for example
    `exchanges` reading `firms_agent.hurdle`, `firms_agent` reading `exchanges.month`, `development` reading
    `government.recap`, `labour` reading `politics.covert_labour`.
  - 47 published paths have no declared reader. Some are read through object reach-ins (R3), such as
    `households.deprivation`. Some look unused: `transport.prices`, `plantations.farm_income`, `community.endorse`,
    `foreign.leverage`.
  - Several rows marked `missing` with build tags C-1, C-2 and C-4 (G01, G02, F04, G05, S02, N02) describe things
    phase C appears to have built (T-0066 to T-0074). They were not re-marked. I did not verify each.
- **Change:** generate the matrix's `from`, `to` and `via` from the code (the `reads` tuples, after R3), keep the
  curated columns (effect, sign, form, anchor) by hand, and fail the kickoff check when a read has no row. Review
  the 47 unread paths once: wire them or stop publishing them. The rule in `sim/design/D4-interaction-matrix.md`, "adding an engine means adding its rows
  first", goes into the task template.

### X3. An impact check for engine changes (M) (the user's point about the economy review)
- **Evidence:**
  - The 1956 economy changes were checked on the standalone sovereign model with one seed, and in one chained World
    run on GDP, poverty and the CPK's vote (A-EC-G5b, A-EC-G6b).
  - What reads the economy's outputs, from the code:

  | Econ output | Read by | For |
  |---|---|---|
  | `econ.politics_inputs` (growth) | politics | approval and the wage grievance, every month, from a value that changes once a year (X5) |
  | `econ.budget` | government, legislature, capacity, capacity_state, development | fiscal room, the budget bill, teachers and beds by head, plan money |
  | `econ.year` (GDP, unemployment) | firms_agent, labour | market size for entry, the opening unemployment |
  | `econ.plan` (through `plan_view`) | econ_m, households, labour, money_v2 | sector output, incomes, wages, the price basket |
  | `econ_m.sector_month` | households, politics, money, builds, labour, ledger | deprivation into politics, jobs grievance, CPI, the export cess |
  | export and import posts | ledger, RBK, money | reserves, notes, prices |

  - Open ends I found for the changes already merged:
    - **A-EC-G5 (harvests into GDP):** growth now differs by seed, so the spread of the approval input changes. T-0090
      (approval responds to news) will be calibrated against approval's behaviour; do it after R1 and with A-EC-G5 on.
    - **A-EC-G6 and G6b (exports from Rs 72 to 123.5 crore in 1956):** the register itself says
      `prices.world_exposure` does not see the new lines and the commodities engine's export values should come from
      the accounts. The register records no check of the ledger's export posts, the export cess (`builds.ledger`),
      the Stabilisation Fund or the RBK sheet after the change.
    - **A-EC-G7 (cover on non-India imports):** changes econ's peg rule only. The RBK engine's cover, which the
      government agent reads (`~rbk.sheet`), is "unchanged". Two actors now act on two different covers until T-0093.
    - **A-EC-G4 (frontier smoothing, `trend_add` −0.0065):** fitted on the standalone model, which has no demography
      handover (R1) and no realised harvests.
    - **T-0093 (behavioural imports, surpluses into reserves), not built yet:** it will touch agriculture (rice
      imports), households (consumer goods), development (capital goods) and money (notes under the currency board,
      so prices). It needs this check more than any change so far.
- **Change:** `world impact`: run N seeds for one or two years from an approved World twice, baseline and changed
  (a parameter override or a git ref), on the same seeds. Output a table grouped by reading engine: each headline
  indicator's mean difference and that difference as a multiple of the spread across seeds. `world diff` already
  compares two runs; this adds ensembles and the grouping by matrix row. Every build task's report attaches it.
  Ten seeds for two years is about two minutes of compute.

### X4. By-elections and story draws happen outside the World (M)
- **Evidence:** `periods/byelections_1953.py` and `byelections_1955.py` are near-copies (11 differing lines). They
  run on a snapshot, "the World is not changed", and winners are seated at approval. So after Kochi went to the
  Community lists in June 1955 the House inside the run kept the old seat until December. `events_1955.py` draws the
  S2 minister the same way. The fault list in skill `simulate` records what this has cost (A-LG-D2).
- **Change:** a vacancy becomes a bus event; the politics engine draws the by-election in its month on its own
  stream and the legislature seats the winner at once. Story draws with an outcome (a resignation) go through the
  negotiations engine's menus, as some already do. Until then, one generic `periods/byelections.py YYYY` that reads
  the deaths from the run.

### X5. Politics sees growth once a year (S to M; lower confidence)
- **Evidence:** `politics.step` reads `econ.politics_inputs["growth"]` every month. The value is published when the
  year closes in December. From January to November approval responds to last year's growth; a failed harvest
  reaches the growth term only the next December, though prices and food stress reach politics at once.
- **Change:** a running twelve-month figure from `econ_m.sector_month` as the growth input, from a start year the
  user sets. Check with X3 first whether it matters; A-PO-S1 says approval barely moves at all.

### X6. The literacy that econ receives falls: section 3, last part.

### X7. Hidden items are filtered by a substring (S)
- **Evidence:** `tools/month_digest.py` hides an item when the text "covert" is in its kind or its JSON. The hidden
  1954 items sit under a key named `hidden_1954`. Skill `simulate` records one hidden-actor mention that reached
  the pages.
- **Change:** a `visibility: public | hidden | exposed` field on events and proposals, required by the bus schema;
  digests, the page lint and the wiki build read the field.

## 7. Events and the proposal stage (E)

### E1. One file per year for what the year specifies (M)
- **Evidence:** the Bandung speech of 1955 is written in five places: the proposal in `timeline/1955/_year.md`,
  `sim/steer/1955.yaml` (`S1-bandung-speech`), `sim/params/news_1955.yaml` (`S1_bandung_speech`),
  `state/registries/stories.yaml` (`S1-1955`) and `state/decisions.md`. The ids differ in each. Effects for one year
  are spread over `news_YYYY.yaml`, `negotiations/YYYY.yaml`, `politics_1955.yaml`, `legislature_1955.yaml` and the
  steering file's shocks. Before 1955 the steering file's shocks were "recorded only" and applied by hand
  (`BRIDGE_FROM = 1955`).
- **Change:** `sim/years/YYYY.yaml` (or a folder) is the single source: decisions with the user's answer, dated news,
  menus, stories, pinned bills, movements, each with one id. The steering file, the news loader, the menus and the
  story registry read it. The proposal page cites the ids. A lint checks that every lettered item of the proposal
  has an answer and either an entry here or the words "no engine effect".

### E2. A machine-readable fate table for real events (S to M)
- **Evidence:** the correlation table (kept, altered, void, news only) is prose in `research/real/YYYY.md`. The
  calendar (`sim/calendar/real/`), the proposal, the writers' brief and the fact-check each restate it.
- **Change:** `research/real/YYYY.fates.yaml`: id, date, what, source tag, fate, the premise or decision behind the
  fate, the engine effect if any. The researcher writes it; `propose`, the month planner and the brief read it; the
  fact-checker marks each row checked.

### E3. Effect sizes by class (S)
- **Evidence:** each story or news item carries its own numbers (`approval: 0.005`, `grievance: {language: 0.08}`),
  marked weak. Hazard news already has a table of classes approved once by the user (`politics_news.yaml`).
- **Change:** the same for stories and dated news: a short table of classes (minor, moderate, major, by kind) with
  sizes approved once. A proposal names the class; a size outside the class is flagged for the user.

### E4. Envelopes and alarms from the ensemble (S): T6 item 4. The stub in `propose.py` becomes real.

### E5. One ensemble command (S to M)
- **Evidence:** `world kickoff` and `gate_c ensemble` are two tools with two output formats. The second is the one
  used for the preview and the built ensembles, and carries year-specific code (`_digest_1954`).
- **Change:** `world ensemble YYYY --to 1956-12 --label preview|built`, with digests as small registered functions.

### E6. Generic period scripts (S): X4, last sentence; also `games_1954.py` and `events_1955.py`.

### E7. Storylines with a due year (S): T4, last part.

## 8. Pages and wiki (P)

### P1. Link health (M)
- **Evidence:**
  - 4,936 wikilinks to 736 distinct targets; 338 targets (841 uses) resolve to no page.
  - The most wanted: T. M. Varghese (42 links), Kerala Development Fund (36), C. Kesavan (20), Panampilly Govinda
    Menon (18), Muslim League (17), Community lists (17).
  - Bare years `[[1949]]` have no target.
  - 314 of the 321 people in `state/politicians.csv` have no page.
  - `tools/build_wiki.py` does not match `[[Title#Section]]` or `[[#Section]]`, so 195 links print as raw text.
  - It lists wanted pages but returns no failure.
- **Change:** fix the link pattern; give year pages a title that bare years resolve to; at phase 6 of each cycle the
  ten most-linked wanted pages go on the writer's list; a script writes stub pages for roster people from the
  roster's own fields (born, party, seats, terms), with no model call; the build prints a count and the lint (T7)
  fails on a new unresolved link in a page being approved.

### P2. The 17 orphan pages (S)
Pages with no inbound link include Ayyankali, Kumaran Asan, Mannathu Padmanabhan, V. K. Krishna Menon and the Battle
of Colachel. A scout can add links from the pages that mention them.

### P3. Stale entry documents (S)
- `CLAUDE.md`, `README.md` and `.claude/commands/bootstrap.md` name `timeline/_baseline-draft.md`; the file is at
  `timeline/archive/_baseline-draft.md`.
- `README.md` describes the starter kit (it lists `/simulate` as a command, omits `/politics`, calls the butterfly
  rules "to be filled in").
- `collab/PHASE-B-RUNBOOK.md` says both "paused" and "complete"; `collab/notes/1955-handoff.md` predates the 1955
  approval.
- `canon/proposals/first-five-year-plan-1953.md` is approved but sits under `proposals/`.
- **Change:** correct the paths; rewrite the README as a short map of the project as it is; mark finished phase
  files as historical in their first line or move them to `collab/archive/`. Moving the approved plan is the
  user's call.

## 9. Is a redesign needed? (D)

No full redesign. Three structural changes and two decisions.

### D1. A persistence contract: everything an engine needs is in the saved World (L)
The World is the unit that is approved, copied and restarted every year, so anything outside it is a source of drift.
Target: after `World.load`, no engine re-derives history. For econ that means saving the model's state arrays
(capital, the last states, the ledger intake) with the World. With R2's rule (no silent skips) and the cross-year
reload test this closes the class of fault behind A-NG6, A-EC-G5b and R1. It is also the condition for D4.

### D2. The year as data (M to L)
E1, E2, R9 and T2 together: one folder per simulated year holding the specification (`sim/years/YYYY.yaml`), the
fates, the cycle record and the decisions, with the proposal page, the steering inputs, the story registry and the
status tool generated from or checked against it. Today the year lives in prose and is copied into parameter files
by hand.

### D3. Project memory as current plus archive, and registers as data (M)
T1 to T4 and R10. The pattern that hurts is "add above the previous one": every memory file only grows, and each
session pays for all of it. Current state small and replaced; history appended elsewhere; registers queried by
command.

### D4. Decision: how long must old years replay? (user)
Today every approved year from 1947 must replay bit for bit on current code. The price is the gates of R5, the parity
tests that grow with each year (many of the slowest tests set up a 1951 World to show it is unchanged), and the
platform problem of R7.
- **(a) Keep it** as now.
- **(b) Freeze eras (recommended).** At each approval, tag the commit (`canon-1955`). Current code must reproduce
  only the last approved year and pass the reload test. Older years are reproduced by checking out their tag; their
  parity tests and gates are retired a year or two behind. The approved Worlds and month records remain the canon
  of record, as they are now.
- **(c)** Freeze 1947 to 1951 now (the import-mode years and the legacy period scripts) and keep (a) from 1952.
  This alone removes the 8 platform failures and the slowest fixtures.
D1 should be in place first, because (b) relies on each year starting only from the saved World.

### D5. Decision: the pace of the cycle (user)
1952 to 1955 were approved between 1 and 4 November, after a week of phase B and C builds, and each year needed its
own builds. Seventy-one years remain. Compute is not the limit: a year runs in about 6 seconds and a 30-seed ensemble in about a minute on four cores. The limits are
tokens and the two stops a year.
- A **quiet-year path**: when the kickoff shows no fork above a set importance, no alarm and no election, the
  proposal is one screen (generated sections plus "approve as recommended"), pages are drafted by script and
  polished (T10), and the batch and next proposal go to the user together. One stop, not two.
- The **autonomy** designed in `sim/design/D5-decisions.md` and `D6-steering.md` (long spans on the agents' choices, stopping at critical forks) is built into
  the steering file (`autonomy:`) and has not been used. It could be tried on a preview span, for example
  1957 to 1960, to see which forks it raises before the user commits to the yearly rhythm for the whole 1960s.
- A rule for builds: most of each year's sessions went to builds found during the proposal. An engine roadmap by
  decade (what must exist before 1960, before the Gulf years, and so on) would move builds off the year's critical
  path.

## 10. How the review was done, and what is verified

- **Read by Claude:** the eight year-cycle skills; the World core (`runner.py`, `state.py`, `contract.py`,
  `steer.py`, `propose.py`, `check.py`, `ensemble.py`); the econ adapter and its consumers; the configuration files
  for engines, modes, versions and adapters; the 1955 steering file and year page outline; the collaboration
  protocol; the A-EC-G rows of the register; the interaction matrix.
- **Measured by Claude in a cloud session** (Linux, Python 3.13, numpy 2.5.3, pandas 3.0.5, scipy 1.18.1):
  - the full suite: 989 passed, 10 failed, 6 min 52 s with `-n auto` on 4 cores;
  - the 1955 steering run re-run in memory from the approved 1954 World: 5.8 s, every indicator identical to the
    approved run, the same counts of events and draws in each month;
  - the econ rebuild comparison of section 3;
  - the coupling report and the indicator scan of the 1955 run.
- **Inventories by five Haiku scouts** (read-only): engine by engine reads, gates, fallbacks and random streams; run
  and data storage; the instruction and state documents; timeline, wiki and link health. I rechecked the figures I
  rely on most (object reach-ins, `except Exception` count, year-seeded streams, registry dates, page statuses, the
  missing baseline path). Counts from the scouts that I did not recheck are the wiki link totals, the meta-phrase
  counts and the per-file line references in R3 and R4; treat line numbers as pointers.
- **Not done:** no engine code was changed; no test was added; the T-0093 design was not reviewed in detail; the
  video pipeline, the pre-1947 period scripts and the politics and legislature packages' internals were not
  reviewed; the size of R1's effect after 1955 was not projected; X5 and X6 are observations, not confirmed faults.

## 11. Suggested sequence

**Before the 1956 kickoff**
1. R1: the user's decisions, the fix from 1956, the cross-year reload test; then recheck the A-EC-G4 trend in the
   World.
2. X6: look at the falling literacy input with R1.
3. X3: build `world impact` and run it for T-0093 and for the 1956 changes already merged.
4. T1, T2, T4: split the memory files (an hour of mechanical work for a scout, reviewed by Claude).
5. R7 items 2 and 5, R8: the test config, `pytest-xdist`, the setup script.

**During the 1956 cycle** (each replaces a manual step of that cycle as it comes up)
6. T6 with E4 at the run review; T7 at the month pages; T8 with R10 at approval.
7. E1 and E2 when the 1956 proposal is written (1956 is an election year, so it has many items to specify).
8. R6 at the kickoff (the streams change from 1956 only).

**After 1956**
9. T3 (the assumption register as data), X1 (the indicator manifest), X2 (the matrix from code), R3, R4, R5.
10. D1, then the user's decision on D4. D5 when the user wants to change the pace.
11. X4, X5, X7, E3, E5, P1 to P3, T10, T12 as time allows.
