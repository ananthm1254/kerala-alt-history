status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-24 by Claude
phase: A-5b (sim/design/D8-build-phase-A.md)
depends: T-0035, T-0039, T-0040 and T-0046 merged (all 2026-10-24). D9 is approved (2026-10-24): the place axis is
80 taluk slots × 3 settlement classes (rural, town, city). Finalised by Claude against the merged code, 2026-10-24.

# T-0043: Demography v2 in the World, conditioned to canon 1949–51, in shadow (deep simulation A-5b)

## Read this first
- The working rules of T-0035 apply: follow the spec literally, work only in the worktree, use the interpreter,
  write `BLOCKED:` when stuck. **Write as you go:** commit after each numbered build step below.
- **Hard constraints:**
  - (a) Parity: the engine runs in `shadow` in every year, so no canon engine reads it (the World raises
    `ShadowLeak` if one tries). `tests/test_parity_1951.py` passes.
  - (b) Conditioning never edits output. It solves the named offsets below, inside their bounds, and logs them. An
    offset outside its bounds is still used. It is written as a **clash** record, not clipped, so the user can
    decide (D7 §3–4).
- Commit message: `T-0043: demography v2 in the World (shadow, conditioned)`.

## Scope
- `sim/kerala_sim/world/engines/demography.py` (new; phase `physical`; key `demography`; class attribute `after = ("population",)`, which `order.sort` reads; engines.yaml has no `after` key)
- `sim/params/demography_v2.yaml` (new: base rates, splits, the town-to-taluk table), `sim/params/conditioning.yaml`
  (new: offset bounds and conditioned years)
- `sim/params/engines.yaml` (one line, `enabled: true`)
- `sim/params/world_modes.yaml`: two rules placed **before** the existing wildcard rows:
  - `{years: "1947-1948", engines: [demography], mode: off}`
  - `{years: "1949-", engines: [demography], mode: shadow}`
- `sim/params/schema.yaml`:
  - `demography.N` (array `[t, u, a, s, c]`, persons);
  - `demography.edu` (array `[t, g, s, c, e]`, shares);
  - `demography.act` (array `[t, g, s, c, k]`, shares, ages 15+);
  - `demography.offsets` and `demography.clashes` (blobs).
- `sim/tests/test_world_demography_v2.py` (new)
- the task status line and `collab/reports/T-0043.md`

## What canon gives (checked by Claude in the merged code, 2026-10-24)
Read these; do not look for anything finer.

| Years | Anchors | Where |
|---|---|---|
| 1947-08 .. 1948-12 | the state total only (interpolated, A-WO1) | `world/engines/population.py` `population(y, m)` |
| 1949 | for each division (`travancore`, `cochin`, `malabar`, `canara`): `hindu`, `christian`, `muslim` at 1 Jan 1949, and the division's `births` and `deaths` in 1949; groups at 1 Jan 1950 | `runs/kickoff-1949-preview-s1949/kickoff.json` → `demography.flows_1949`, `demography.jan1950_groups` |
| 1950, 1951 | groups by division × (hindu, christian, muslim) at 1 January and the next 1 January; state `births` and `deaths` | `world.state["population"]` in native years (`population.groups` = `{"jan", "next"}`, `population.vitals`); the same values are saved in `runs/world-1951-03_1951-12-month-1951-s1951/world_approved/population/population.json` (`groups_by_year`, `vitals`) |

So the conditioned span is **1949-01 to 1951-12**. Before 1949 there is nothing to condition on below the state total,
and the engine is `off` there.

## Goal
**The engine.** The cohort kit (T-0039, `world/kits/cohort.py`) becomes the World's demography engine on the array
`demography.N[t, u, a, s, c]`, with shares `demography.edu` and `demography.act` (D1 §2.2). It reads
`population.groups` and `population.vitals`, both lag 0, which is why it runs after `population`. Where available it
also reads `society.rows` and `flows.year`. It writes only its own `demography.*` paths.

**Conditioned years (1949–51).** Each January the engine solves the year's offsets on a scratch copy, then steps the
twelve months with them. The offsets are:

| Year | Mortality offset | Fertility offset |
|---|---|---|
| 1949 | one level multiplier on `mx` **per division**, so the division's simulated deaths in 1949 equal canon's | one level multiplier on ASFR **per division × group** (hindu, christian, muslim), so each group's total at 1 Jan 1950 equals canon's |
| 1950, 1951 | **one** multiplier for the whole state, so state deaths equal `population.vitals["deaths"]` | per division × group, so each group's total at the next 1 January equals canon's |

- The three Hindu communities (savarna, avarna, dalit) share the Hindu group's fertility offset.
- Solve by bisection: the mortality offset first, then the fertility offsets, then alternate until every target is
  met to 1e-10 relative (at most 6 alternations). Divisions are independent once the mortality offset is fixed.
- **Checks, not targets** (go in the report):
  - 1949: division births against canon;
  - 1950–51: state births against `vitals["births"]`;
  - every January: the community shares within each group.
- **Conversions.** If a canon year shows conversions between groups (`flows_1949` rows have a `conversions` field),
  move them as transfers before solving, with the A-CO9-style age profile. Do not let a fertility offset absorb them.
  If all are zero, say so in the report.
- Each offset is logged as `A-CC-demography-<year>` with its value.
- Bounds come from `conditioning.yaml`: default 0.75–1.25 times the base rate (D7 §3).

**Native years (from 1952).** Offsets are 1.0 and the base rates run. The engine stays in shadow until the user
promotes it. The report gives the 1952 CBR and CDR against December 1951 conditioned values (the "jump" of D7 §5).

**Started late.** If the engine first steps in a month other than 1949-01 with no saved state (the parity replay starts
at 1951-03 from a World saved before this engine existed), it builds the initial state from the January anchor of
the current year. It conditions over the remaining months of that year, towards the next January target
(A-DM2-10).

## Build steps (commit after each)
1. **Initial state at 1 January 1949**
   - **Divisions × groups**: from `flows_1949` (the `hindu`, `christian`, `muslim` fields).
   - **Ages**: the 1951 census age-sex shape, the `kerala` rows of `kerala_census_age.csv` (10-year groups split
     evenly, as `backtests/bt_cohort.py` `load_initial_population`), the same shape for every division (A-DM2-1).
   - **Taluks**: the division's taluks from `crosswalk.taluk_slots(1949)` and `politics/geography.load_base()`. Fit the
     2011 `pop2011` share × the taluk's `hindu`, `christian`, `muslim` columns to the canon division × group totals by
     IPF, as `politics/electorate.community_shares` does with `div_strata` (A-DM2-2, as A-PO-G1).
   - **Hindu split**: dalit = the taluk's `sc` share (capped at `hindu`). The rest are savarna and avarna in the ratio
     `politics/params.py` `hindu_split[division]` (A-PO-E2, from society A-S1). This is the same rule as
     `electorate.community_shares`.
   - **Settlement class**: from `sim/data/manual/towns_1951.csv` (T-0046):
     - Each 1951 town goes to a taluk slot. Match the town name to `taluks_base.taluk`; write every non-obvious
       match into a `towns_to_taluk` table in `demography_v2.yaml`, with a reason for each. Towns you cannot place
       are listed in the report and left rural.
     - A town in the D9 city list (`trivandrum`, `cochin` = Mattancheri + Ernakulam + Fort Cochin, `calicut`,
       `quilon`, `mangalore`, `thrissur`, `alappuzha`, `cannanore`, `tellicherry`, `kottayam`, `palakkad`) is
       class `city`. Every other town is `town`.
     - Each taluk's town and city shares are the 1951 town populations ÷ the taluk's population. They are held at
       their 1951 values in 1949 (A-DM2-6). Age, sex and community mixes in towns equal the taluk's (A-DM2-9,
       placeholder).
     - The three supplementary Trichur towns count as towns.
2. **Base rates (A-DM2-5)**
   - **ASFR**: the 1971 Kerala ASFR shape from `kerala_vital_rates.csv` × the T-0039 factor for 1951–60 (A-CO11),
     × the legacy community differential (`engines/demography.py`: `f = (0.0, 0.05, 0.08)` for hindu, christian,
     muslim, as `1 + f`).
   - **mx**: `mx_from_e0` on the 1971 ASDR standard, with the 1951–60 decade e0 used in `bt_cohort.py`.
   - **Same base for every division.** The offsets carry the differences.
   - Put all of these in `demography_v2.yaml`, with sources.
3. **The conditioning solver and the month step**, as above. Use the kit's `step_month(rates, mort_mult,
   fert_mult, out_rate, inn)`. `mort_mult` and `fert_mult` are arrays broadcast over places in the division and
   communities in the group.
4. **Migration**: if `flows.year` holds draws for the year (returns, Hajj, Pakistan), spread them by month with the
   A-CO9 age profile. It is empty in the approved 1950–51 Worlds. Then migration is zero and the report says so.
5. **Education and activity shares**
   - **Education (`demography.edu`)**: literate against none, from the society engine's literacy by division ×
     stratum × sex (`society.rows`). If they are absent at 1949-01, use the 1950 rows in the approved 1951 World's
     state. Grades above literacy use A-DM2-3 placeholder ratios, listed in the report: the 1961 census education
     CSV from T-0038 has no data rows.
   - **Activity (`demography.act`)**: the class shares from `politics/electorate.build`, aggregated to division ×
     community, for ages 15+ (A-DM2-4). The 1961 census worker ratio is unavailable (same CSV), so say so.
   - Both are shares, held constant through 1949–51 in this task.
6. **Tests and the report.**

## Tests: `sim/tests/test_world_demography_v2.py`
```python
def test_initial_state_matches_anchor():  # 1949-01: division x group totals equal flows_1949 to 1e-9
def test_conditioned_totals():   # 1949-01..1951-12 (the engine alone, anchors from the files above): each division x group
                                 # total equals canon each 1 January 1950, 1951, 1952 to 1e-9 relative
def test_deaths_match():         # 1949: each division's deaths equal flows_1949; 1950-51: state deaths equal vitals
def test_offsets_logged():       # every year has its offsets with bounds; clashes listed if any
def test_identity():             # the population identity closes every month
def test_settlement_split():     # the eleven cities sit in class city; town + city total at 1951-03 is within 5% of the
                                 # towns_1951 sum on the same taluks (scaled to canon); unplaced towns are listed
def test_native_1952_smoke():    # 1952 native in shadow from the conditioned end-1951 state completes; CBR and CDR reported
def test_started_late():         # starting at 1951-03 with no state reaches the 1952-01 anchor to 1e-9
def test_no_canon_reads_shadow():# parity holds with the engine enabled
```
Tests that need the engine alone may drive it with a small World built from `make_world(only=[...])` or call its
methods directly. They must not write under `sim/runs/`.

## Done when
- The tests pass, the full suite passes, and parity passes.
- The report gives:
  - the offset values by year and division (and group), their bounds, and any clashes;
  - the checks (births against canon, community shares);
  - the 1952 CBR and CDR against December 1951;
  - the towns placed and unplaced, and every A-DM2 assumption.

## Notes from the T-0039 review (Claude, 2026-10-24)
- **Base rates for the 1950s** use the corrected T-0039 backtest: the 1951 total on 1961 territory (13,549,118,
  `[W]`) and the decade fertility factor A-CO11. Canon's 1949–51 CBR (about 43) is above the real-Kerala base
  (about 39), so expect fertility offsets near 1.1. That is a finding to report, not a reason to change the base.
- **Pre-1971 migration** is zero in the backtest (A-CO10), and the 1960s interstate out-migration has no source yet.
  This task needs neither: 1949–51 migration comes from `flows`.

## Context
- `sim/design/D1-schema.md` §2, `D7-canon-conditioning.md` §3–5, `D9-urban.md` §3–4
- `sim/kerala_sim/world/kits/cohort.py`, `sim/backtests/bt_cohort.py` (T-0039)
- `sim/kerala_sim/world/engines/population.py`, `society.py`, `flows.py`; `sim/kerala_sim/world/crosswalk.py`
- `sim/kerala_sim/politics/electorate.py`, `politics/geography.py`, `politics/params.py`
- `sim/kerala_sim/engines/demography.py` (the legacy annual model and its A-D assumptions)

## Review
**Claude, 2026-10-25: accepted.** Built by a Sonnet session while agy's quota was out.
- **Results.**
  - The conditioned totals equal canon each January.
  - Canon's births are reproduced by division (1949) and for the state (1950–51).
  - All 124 towns are placed.
  - The 1952 native jump is CBR −3.4 and CDR +0.9 per 1000.
  - Full suite after merging: 420 pass, including parity.
- **Clash, for the user (D7 §4).** The Christian fertility offset is 1.26–1.29 in every conditioned year, above the
  1.25 bound. The legacy engine grows Christians faster than the base differential (+5%) allows. **Revised 2026-10-25 after the R-D1 research** (`research/gemini/R-D1-population-1931-71.md`, being verified).
  Real Kerala's Christians grew at the Hindu rate in 1941–51 (+24.8% against +24.8%) and slightly faster in 1951–61
  (+27.0% against +23.2%; K.C. Zachariah, CDS WP 468, Table 1). So the engine's real-grounded base is about right, and the clash
  says canon's legacy engine grows Christians faster than real history did in 1949–51 (with no conversions).
  Recommendation: do **not** widen the bound. Keep the clash on record, and offer the user a canon-amendment review of
  the 1949–51 community totals (D7 option 3) when the retro-fill amendment for those years is proposed.
- **For later.**
  - The Hindu sub-communities keep fixed shares, because they share one rate set.
  - Several town-to-taluk matches rest on reading 2011 boundaries: Kanyakumari, Shenkottai, Kasaragod.
  - The full suite now takes about 14 min, against about 4.5 before. T-0049 measures whether the demography engine
    is the cause.
