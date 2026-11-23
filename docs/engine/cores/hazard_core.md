# hazard_core (`sim/kerala_sim/core_v3/hazard_core.py`)

**Switch:** `hazard.on` (default 1; 0 = nothing computed, the old path). Death deviation is a separate switch, `hazard.deaths.on` (default 1; 0 = deaths are reported only).
**V3-n:** V3-202 (light disasters: floods, landslides, cyclones; capacity, relief, reporting), V3-245 (deviation deaths into the cohort array), V3-260 (environment multiplier `env_haz`, read if present). **Design source:** Neon round 9 section C (sections 1, 2, 6.2), cut to three hazards; Hydrogen round 9 4B and `disasters_kerala.csv` for the record anchors.

## Purpose
Models floods, landslides and cyclones that hit Kerala's capital stock, deaths and houses, by division and month. The monsoon rainfall drives the flood and landslide arrival rates, so the hazards cascade. Only the deviation from the normal-monsoon expectation is applied, because the 1961 capacity, depreciation and budget already carry the baseline loss. Relief flows through the ledger as transfers and reconstruction purchases.

## Model
- Event arrival: Poisson counts with a rainfall-elastic rate (ad hoc power of the monthly rain ratio, normalised to the 1901-60 mean; Neon round 9 form). Shocks run draws Poisson counts; plain runs take the expectation.
- Severity: lognormal with unit mean (`sigma` = `hazard.sev_sigma`; Neon's GPD tail for floods is not used).
- Capacity damage: vulnerability-matrix allocation (Neon 2.1 shape, GUESS entries) normalised to a capacity-weighted mean of 1.
- Relief: a lagged payment profile on the deviation (ad hoc, policy levers).
- Deaths and houses: per-event constants (record averages, `hazard.deaths`, `hazard.houses`).

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `norm` | 3 hazards x 12 months | mean of (rain ratio)^beta over 1901-60, for normalising the rain multiplier |
| `vn` | 3 hazards x 13 sectors | vulnerability, capacity-weighted mean 1 |
| `kval0` | Rs lakh | capital value (`k_gdp` x 12 x cutover capacity), turns a loss into a share |
| `cap0_sum` | Rs lakh a year | cutover capacity sum |
| `hist["hazard_ring"]` | list, Rs lakh real | relief owed, last months (length of `relief_lag`) |
| `hist["hazard_year"]` | dict | year totals: loss, deaths, houses, relief, deviation, events by hazard |
| `s.sec.cap` | sectors | capacity, reduced by the deviation (the only stock written) |

## How it works (each month; yearly steps marked)
**Calibration** (`calibrate`, once):
1. `ratio = rain / normal` by year and month. `norm[h, mo] = mean(ratio^beta_h)` over the years.
2. `vn = V / (sum(V x cap0)/cap0_sum)`; `kval0 = k_gdp x 12 x cap0_sum`.

**Each month** (`step`; returns if `hazard.on` <= 0):
3. Rain ratio `rr` = `m["rain_ratio"]` clipped [0.2, 4]. Multiplier `mult_h = rr^beta_h / norm[h, mo]`, with beta = `hazard.rain_beta` (cyclone 0.0).
4. Baseline events this month `base_n_h = rate_h x season_h[mo]` (rate = `hazard.rate`; season = `hazard.season`).
5. Arrival `lam_h = base_n_h x mult_h x pulse_h` (`hazard.pulse`, a dated scenario multiplier); if `env_haz` is in `m`, `lam` is multiplied by it (V3-260).
6. Events: plain run `ev = lam`, severity 1. Shocks run: `ev ~ Poisson(lam)` on `sim.rng("hazard")`; severity per hazard is the mean of `ev` lognormal draws with `mu = -sigma^2/2`, `sigma = hazard.sev_sigma`.
7. Real loss (Rs lakh, 1961 prices): `real_h = ev_h x sev_h x loss_h` (`hazard.loss`).
8. Deviation from the baseline: `dev_h = real_h - base_n_h x loss_h`; `f = dev / kval0`.
9. Capacity damage: `frac = sum_h f_h x vn_h` (by sector); `cap = cap x clip(1 - frac, 0, 1)`, written to `s.sec.cap`.
10. Relief (`hazard.relief_share`, `hazard.relief_lag`): `ring` appends `sum(dev) x relief_share`; `owed = sum_k lag_k x ring[-1-k]`; `amt = owed x (sum cap / cap0_sum) x price`, where `price` is the capacity-weighted sector price index (1.0 at cutover).
11. Split: `cash = amt x (1 - rebuild_share)` goes to `m["transfers"]`; `amt - cash` goes to `m["G_purch"]`. Both post through `fiscal.settle`.
12. Deaths and houses: `deaths_h = ev_h x sev_h x deaths_h`; `houses_h = ev_h x sev_h x houses_h`.
13. Death deviation (V3-245, `hazard.deaths.on` = 1): `ex_h = (ev_h x sev_h - base_n_h) x deaths_h x hazard.deaths.scale`; by division `(ex x div_w).sum(over h)` goes to `demography.apply_extra_deaths` (persons removed, capped by `hazard.deaths.max_share`). Returns the persons applied.
14. Year record: `hist["hazard_year"]` accumulates; at month 12 the year dict is written to `m["hazard"]["year"]` and reset.
15. `m["hazard"]` = events, loss, deviation, relief, deaths, houses, loss by division (`div_w`), deaths applied, capacity loss fraction.

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| `m["rain_ratio"]` | monsoon driver (from the World's rain index) |
| `m["env_haz"]` | environment multiplier (V3-260), optional |
| `s.sec.cap`, `s.sec.price` | sector capacity and price index |
| `s.label` | month |
| `sim.rng("hazard")` | event draws (shocks run only) |
| `sim.demography.apply_extra_deaths` | death deviation (`demography.md`) |
| levers | `hazard.on`, `hazard.rate`, `hazard.loss`, `hazard.season`, `hazard.rain_beta`, `hazard.pulse`, `hazard.vuln`, `hazard.div_w`, `hazard.deaths`, `hazard.deaths.on`, `hazard.deaths.scale`, `hazard.deaths.max_share`, `hazard.houses`, `hazard.k_gdp`, `hazard.sev_sigma`, `hazard.relief_share`, `hazard.relief_lag`, `hazard.rebuild_share` |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| ledger (via `fiscal.settle`) | `m["transfers"]` += cash relief; `m["G_purch"]` += reconstruction purchases |
| sectors (capacity) | `s.sec.cap` reduced by the deviation |
| demography | persons removed from the cohort array (`apply_extra_deaths`) |
| reporting | `m["hazard"]` (per month; `year` in December) |
| not applied | deaths are not sent to health_core (epidemics are in health_core, separately) |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `hazard.on` | 1 | switch | calibration | 1 = capacity damage and relief on; 0 = old path |
| `hazard.rate` | flood 0.6, landslide 0.8, cyclone 0.15 | events a year at normal monsoon | calibration | record 1955-66 anchors (Hydrogen 9 4B) |
| `hazard.loss` | flood 500, landslide 60, cyclone 300 | Rs lakh, 1961 real, per event | calibration | GUESS for landslide and cyclone |
| `hazard.season` | by month (flood Jun-Aug peak; landslide Jun-Sep; cyclone Oct-Dec) | share of year | calibration | Neon sigma 3.2, 2.8, 2.5 |
| `hazard.rain_beta` | flood 1.8, landslide 2.1, cyclone 0.0 | elasticity | calibration | Neon; here monthly total, so generous |
| `hazard.pulse` | 1.0, 1.0, 1.0 | multiplier | policy | dated scenario lever for a named disaster |
| `hazard.vuln` | 3 x 13 matrix | share | calibration | sector vulnerability (GUESS, Neon 2.1 shape) |
| `hazard.div_w` | 3 x 5 matrix | share | calibration | division weights (GUESS from record) |
| `hazard.k_gdp` | 2.5 | years | calibration | capital value over annual capacity (GUESS) |
| `hazard.sev_sigma` | 0.9 | sigma | calibration | lognormal severity (shocks run; GUESS) |
| `hazard.deaths` | flood 44, landslide 4, cyclone 20 | persons per event | calibration | record averages (cyclone GUESS) |
| `hazard.deaths.on` | 1 | switch | calibration | deviation deaths into the cohort array (V3-245) |
| `hazard.deaths.scale` | 1.0 | multiplier | calibration | GUESS |
| `hazard.deaths.max_share` | 0.01 | share | calibration | guard on one month's removal per division |
| `hazard.houses` | flood 5400, landslide 300, cyclone 3000 | houses per event | calibration | record (1955-66 floods) |
| `hazard.relief_share` | 0.5 | share | policy | relief as a share of the deviation (GUESS) |
| `hazard.relief_lag` | 0.5, 0.3, 0.2 | share | policy | payment profile this month and next two |
| `hazard.rebuild_share` | 0.6 | share | policy | reconstruction purchases vs cash transfers |

## Calibration and data
- Record anchors: `disasters_kerala.csv` and Hydrogen round 9 4B (1955-66: a damaging flood in 7 of 12 years; flood rows average 44 deaths and 5,400 houses; 257 deaths in 63 fatal landslides = 4 each).
- Capital loss: 1955-66 flood events average about Rs 5.0 crore; the 1961 flood about Rs 18.5 crore (V3-202 lever note).
- The 1961 capacity and budget already carry the baseline loss; only the deviation is applied (no double count).
- GUESS: `loss` for landslide and cyclone; `vuln`, `div_w`, `k_gdp`, `sev_sigma`, `relief_share` (the 1961 flood relief memorandum is not in the repo), `deaths.scale`, cyclone deaths and houses.

## Tests
- `sim/tests/test_core_v3_hazdeaths.py`: death deviation (V3-245): off reports only and on removes the deviation; all views of the population agree and the ledger holds; a plain run without a pulse moves population by rain only and off is the old path; shocks run keyed; deaths follow division weights.
- `sim/tests/test_disasters.py` (severity threshold, exposure table, 1924-size flood check, severity scaling): tests the older disasters model, not checked in detail here.

## Known faults, held items and policy decisions
- Stale documentation (bug, docs only): the module docstring and COVERAGE.md ("deaths into demography held") say deaths are not in demography. V3-245 applies them (`hazard.deaths.on` 1). Update the docstring and COVERAGE row.
- Held (V3-202, COVERAGE.md): insurance (`hazard.insured` 0, not in the code path shown); coastal erosion; droughts (carried by `rice.crop_real` and the rain indices); epidemics (health_core); the monsoon latent-factor copula; the certainty-equivalent (Jensen) multiplier, so a plain run is biased by a Jensen term.
- Policy decision: `hazard.pulse`, `relief_share`, `relief_lag`, `rebuild_share` are dated or policy levers.
- Weak (GUESS): `loss` for landslide and cyclone; `vuln`, `div_w`, `k_gdp`; deviation deaths are spread across the age range (V3-245, see `demography.md`).
- Source: ASSUMPTIONS V3-202, V3-245, V3-260; COVERAGE.md (hazards and disasters rows).
