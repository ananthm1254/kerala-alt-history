# demography_core (`sim/kerala_sim/core_v3/demography.py`)

**Switch:** `demog.cohort` (default 1 = the legacy cohort kernel steps the population; 0 = the crude-rate slice rule of V3-20, the earlier path). There is no `.on` switch for the core itself: the class is always loaded.
**V3-n:** V3-20 (crude rates, superseded as default), V3-43 (cohort kernel, default), V3-47 (labour force follows age and sex), V3-73 (cut label), V3-245 (disaster deaths into the cohort array), V3-248 (urban overlay written into the cohort array). **Design source:** `collab/core-v3/` demography entries in `COVERAGE.md` (domain 3b, "done"); no separate design note.

## Purpose
Keeps Kerala's population by single year of age, sex, taluk slot, settlement and community, stepped monthly, so that the labour force, consumption, credit and the cells (persons) follow the people. The default path wraps the legacy `DemographyCore` (cohort-component kernel, `kits.cohort`) unchanged; the core only moves its results into the v3 bands and cells and adds the hooks from health, hazard and urban.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `s.pop.n` | 5-year bands (21) x settlement x sex x community (5-dim, summed over slots) | v3 population bands, persons |
| `s.pop.births_ytd`, `deaths_ytd` | persons | year-to-date counts, read at calibration |
| `s.pop.div_of_slot` | slot -> division (5) | maps the 80 taluk slots to the 5 divisions |
| `s.cells.persons` | division x settlement x community x class (with `cs`) | cell persons, recomputed from the slot totals each month |
| `cal["cbr0"]`, `cal["cdr0"]` | per thousand a year | crude birth and death rates at calibration (V3-20 path) |
| `cal["pop_w"]` | copy of `s.cells.cs` | cell weights |
| `self.core` (`N`, 80 x 3 x 101 x 2 x 5), `self.off` | persons; offsets | legacy cohort array and its 1961-12 mortality and fertility offsets (loaded from `core_v3_out/demog_1961-12.pkl`, keyed by cut) |
| `self.cohort` | bool | whether the cohort path is active |
| `self._part`, `self._lf_ref` | participation table; reference labour force | used by the labour age adjustment |

## Model
- Cohort-component demography (default path): single-age x sex x community x taluk-slot kernel (legacy `kits.cohort`), with ageing 1/60 of each band a month and births and deaths from the kernel's offsets.
- Crude-rate slice rule (V3-20, `demog.cohort = 0`): births and deaths as crude rates with linear trends; ad hoc age allocation by profile levers.
- Labour participation by age and sex (V3-47): fixed 1961 Census rates applied to the age structure (ad hoc weighting).
- Money follows people (V3-248): ad hoc pro-rata transfer of deposits and expected income to gaining cells.

## How it works (each month; yearly steps marked)
**Calibrate** (`calibrate`, once at build):
1. `avg = pop - 0.5 (births_ytd - deaths_ytd)`; `cbr0 = births_ytd / avg x 1000`; `cdr0 = deaths_ytd / avg x 1000`.
2. `cohort = demog.cohort > 0`; if on, load the cached 1961-12 cohort core and offsets (`load_core`).

**Crude-rate path** (`step`, when `cohort` is false; V3-20):
1. `cbr = cbr0 + demog.cbr_trend x n/12`, `cdr = cdr0 + demog.cdr_trend x n/12` (`n` = months since cutover).
2. `births = cbr/1000/12 x total persons`; `deaths` likewise with `cdr`.
3. Ageing: `move = bands/60` (1/60 of each band moves up each month); the top band keeps nothing from below; the oldest band's move is dropped.
4. Deaths: `w = bands x mortality_profile[band]`; `bands -= w x deaths / sum(w)`.
5. Births: women in bands 15-44 weighted by `fertility_profile`, by slot x settlement x community: `wm`; births go to age band 0 as 0.512 to sex index 0 and 0.488 to sex index 1, shared by `wm`.
6. Slot totals, then `cells.persons = slot persons (by division) x cs`.

**Cohort path** (`step_cohort`, default; V3-43):
1. Health hook: `m["health_mort"]` (extra mortality, 4 divisions x 101 ages) is passed as `mort_extra`; `m["health_fert"]` (fertility factor by division) multiplies `off.fert`. Both are present only while `health.on` is 1.
2. `core.step_full(off, mort_extra)` steps the kernel (legacy code, not edited); `births_deaths(out)` gives the month's births and deaths.
3. `pop.n` is rebuilt from the cohort array (`_bands`); `births_ytd`, `deaths_ytd` accumulate.
4. Cell persons: slot totals by division x `cs` (as step 6 above).
5. Labour age adjustment (V3-47, when `labour.age_part` > 0): persons by band and sex are weighted by 1961 Census participation in four age groups (0-14: 2.24/1.87; 15-34: 76.53/32.64; 35-59: 94.44/37.33; 60+: 65.64/14.79 percent, male/female; percentages /100). `lf = sum(n x part) / reference`; `m["lf_age_adj"] = lf / (n / reference n)`. The reference is the first month's value (`_lf_ref`). This is a multiplier on labour force, not a count.

**Disaster deaths** (`apply_extra_deaths`, V3-245; called by hazard_core):
1. For each division `d`, `tot` = persons in the division; `f = 1 - clip(dd[d]/tot, -lim, lim)` with `lim = hazard.deaths.max_share` (0.01).
2. The cohort array (or `pop.n` on the crude path) is multiplied by `f` in that division; removed persons `tot x (1-f)` go to `deaths_ytd` and `m["deaths"]`. Negative `dd` restores people.
3. Bands and cell persons are rebuilt.

**Change array** (`add_array`, V3-248; called by the urban overlay at each January):
1. `N += dN`, floored at 0; bands and cell persons are rebuilt.
2. Money follows people: for each cell, `lose = max(Pb - Pa, 0)/Pb` (share of persons that left); `gain = max(Pa - Pb, 0)`. Deposits and `h["Ye"]` (expected income) lose `lose` x their value; the released amount is shared among gaining cells in proportion to `gain`. Money is conserved.

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| `sim.n_month()` | months since cutover (drives the crude trends) |
| `m["health_mort"]`, `m["health_fert"]` | health_core factors (only while `health.on` = 1) |
| `m["deaths"]` (read/added) | hazard deaths added here |
| levers | `demog.cohort`, `demog.cbr_trend`, `demog.cdr_trend`, `demog.mortality_profile`, `demog.fertility_profile`, `labour.age_part`, `hazard.deaths.max_share` |
| `state.cal` | `cbr0`, `cdr0`, `pop_w` (calibration) |
| `sim.cut` | selects the cached cohort core (V3-73) |
| `h["Ye"]`, `cells.deposits` | money that moves with people (V3-248) |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| labour | `m["lf_age_adj"]` (labour force multiplier, V3-47) |
| other cores (readers, not traced here) | `s.pop.n` bands, `s.cells.persons` |
| `m` | `m["births"]`, `m["deaths"]` (per month) |
| `s.pop` | `s.pop.births_ytd`, `s.pop.deaths_ytd` (year-to-date counts) |
| urban overlay | `add_array` target (the cohort array) |
| ledger | none directly; money moves by `add_array` only |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `demog.cohort` | 1.0 | switch | calibration | 1 = legacy cohort kernel; 0 = crude-rate path (V3-20) |
| `demog.cbr_trend` | -0.3 | per 1000 a year | calibration | crude birth rate trend (crude path only) |
| `demog.cdr_trend` | -0.4 | per 1000 a year | calibration | crude death rate trend (crude path only) |
| `demog.mortality_profile` | 3.0, 0.5, 0.3, 0.3, ... (21 values) | relative | calibration | age profile of deaths (crude path) |
| `demog.fertility_profile` | 0 ... 0.9 (21 values) | relative | calibration | births by women of each band, 15-44 (crude path) |
| `labour.age_part` | 1.0 | switch | calibration | 1 = labour force follows age and sex structure (V3-47) |
| `hazard.deaths.max_share` | 0.01 | share | calibration | cap on one month's disaster deaths as a share of a division (guard) |

Note: the profile levers are used only on the crude path. The cohort path does not read them.

## Calibration and data
- Crude path: `cbr0` 36.6 and `cdr0` 15.9 per thousand at 1961-12 (V3-20), from the cutover state's year-to-date counts.
- Cohort path: the 80 x 3 x 101 x 2 x 5 array is the World's demography engine state at 1961-12 (`load_core`, cache `sim/core_v3_out/demog_1961-12.pkl`). Its offsets are held at 1961-12 values; the legacy re-solves them each January to its own targets, which v3 does not have (V3-43).
- Participation rates (labour age adjustment): 1961 Census by age (V3-47), as in the note.
- The sex split of births (0.512 / 0.488) and the profile values are carried from the existing configuration; source not stated in the file. See code.
- Unverified: the sex coding of index 0 vs 1 is taken as in the code; the file's comment says male/female.

## Tests
- `sim/tests/test_core_v3_demography.py`: population within 0.5 percent of the legacy run each year 1962-66 (`test_population_within_half_a_percent_each_year`); cell persons follow the kernel (`test_cells_follow_the_kernel`); determinism.
- `sim/tests/test_cohort.py`: legacy kernel (identity closes, ageing, zero rates, ASFR from TFR, mx from e0, round trip, backtest). Tests `kits.cohort`, not this file's glue.
- `sim/tests/test_core_v3_hazdeaths.py`: `apply_extra_deaths` (V3-245): off reports only; on removes the deviation; ledger and views agree; deaths follow division weights.
- `sim/tests/test_demography_level.py`: the level of the retrofill offsets (legacy path).

## Known faults, held items and policy decisions
- Held (policy/build): migration inflow from flows and event deaths in the cohort path are not wired (V3-43 "held"; COVERAGE.md "migration: not yet, step 6").
- Held (HEALTH-EDUCATION.md): the crude-rate demography path (`demog.cohort = 0`) is "not wired" in the health and education work.
- Policy decision (GUESS): disaster deaths are spread over the division's age range pro rata (V3-245). The age mix of flood and slide deaths is not known.
- Policy decision: offsets are held at 1961-12 (V3-43), so the cohort path does not re-solve to targets. Effect on 1962-66 population within 0.5 percent is the measured test.
- Weak: the 0.512 / 0.488 birth split and the `labour.age_part` participation table are taken from existing configuration; not checked here.
- Source: ASSUMPTIONS V3-20, V3-43, V3-47, V3-73, V3-245, V3-248; COVERAGE.md (population, migration, disasters); HEALTH-EDUCATION.md (hooks, held items).
