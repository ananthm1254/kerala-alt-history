# Real exchange rate core (`sim/kerala_sim/core_v3/rer.py`)

**Switch:** `rer.on` (default 1; 0 reports q and mu_T only, bit-identical otherwise). Off by default for the crawl (`rer.crawl_on` 0) and sterilisation (`rer.zeta` 0); these are canon questions.
**V3-numbers:** V3-56 (see `collab/core-v3/ASSUMPTIONS.md`). **Design source:** Neon round 2, section 2 (real exchange rate and Dutch disease channels).

## Purpose
Reports the real exchange rate and the tradable margin every month and runs the Dutch-disease channels: exports respond to the real rate, household investment moves from tradable to non-tradable sectors when the tradable margin falls, wages and labour composition move with relative sector utilisation, and the non-tradable share of remittance-financed spending changes. It is the link between the external sector and the domestic cost structure.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `cal["rer"]["w_nt"]` | vector over sectors 8-12 | cutover output weights of the non-tradable sectors |
| `cal["rer"]["mu0"]` | share | cutover tradable margin, surplus over output of sectors 0-7 |
| `h["rel"]` | vector of 13 | relative wage index by sector (1 = the cutover; sector 11 pinned at 1) |
| `h["g_realloc"]` | vector of 13 | employment composition multiplier (total unchanged) |
| `h["rer_q"]`, `h["rer_f"]` | index; share | real exchange rate q and the investment-channel factor f_T |
| `h["P_NT_prev"]`, `h["pi_nt"]` | index; log change | last month's non-tradable price index and its change |
| `h["E_crawl"]`, `h["cover_prev"]` | index; months | managed crawl multiplier (off) and last cover |
| `h["ster"]` | Rs lakh | sterilisation stock (off) |

## Model
- **Real exchange rate (definition, Neon round 2 section 2).** `q = E x P*_T / P_NT`, relative to the cutover, with `P_NT` the cutover-weighted price of non-tradable sectors 8-12 and `P*_T` the world import price index.
- **Dutch-disease channels (ad hoc rules, Neon round 2).** Export volume `(q/q0)^eps_X` on the exported share; investment shifts from tradable to non-tradable sectors by the factor `f_T = clip((mu_T - mu_min)/(mu_T0 - mu_min), 0, 1)`; wages follow utilisation with an elasticity `omega_u`, and spill over to tradables above the threshold `psi_bar` with `omega_spill`.
- **Labour composition (partial adjustment, EMA-type):** target `f* = rel^sigma_L` (normalised), then `g += lambda_L (f* - g)`.
- **Managed crawl (ad hoc rule, off by default):** `d = chi1 (pi_nt - pi_star) - chi2 (cover - res_target)`, clipped to ±`rer.band`.

## How it works (each month; yearly steps marked)
1. **pre (after the world boundary).** Managed crawl (only if `rer.crawl_on`): `d = chi1 x (pi_nt - pi_star) - chi2 x (cover - res_target)`, clipped to ±`rer.band`; `E_crawl *= exp(d)`. The exchange rate `m["E"]` and the border prices are multiplied by `E_crawl` (off, so 1.0).
2. **post (after production).**
   - Non-tradable price index `P_NT = sum(w_nt x p[8..12])`; `pi_nt = ln(P_NT / P_NT_prev)`.
   - Real exchange rate `q = E x import_world / P_NT` (relative to the cutover; `m["rer"]["q"]`).
   - Tradable margin `mu = surplus[0..7] / out[0..7]`; investment-channel factor `f_T = clip((mu - mu_min)/(mu0 - mu_min), 0, 1)` (`h["rer_f"]`).
   - `h["cover_prev"]` is the cover of the month.
3. **Wages (if `rer.on`).** Utilisation ratio `ut = util / uref`; `u_NT = sum(w_nt x ut[NT])`.
   - NT relative wages: `rel[NT] *= exp(omega_u x (u_NT - 1))`; PAE sector fixed at 1.
   - Spillover: `gap = max(0, rel_NT_mean / rel_T_mean - psi_bar)`; `rel[T] *= exp(omega_spill x gap)`.
4. **Labour composition (if `rer.on`).** Target `f* = rel^sigma_L`, normalised so total employment is unchanged. `g += lambda_L x (f* - g)`, renormalised; `L_s = L_s x g`; `sec.employment` is set to it.
5. **Investment and exports (used by the next month).** The `f_T` factor moves household investment from the tradable to the non-tradable sectors (`market_trade`); the export volume factor `(q/q0)^eps_X` is applied in `market_trade`. Remittance NT share 0.68 against 0.45 (dormant before 1973).
6. **Report.** `m["rer"] = {q, mu_T, mu_T0, f_T, P_NT, rel_nt, rel_t, E_crawl}`.

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| `world_boundary` | `m["E"]`, `m["import_world"]`, `m["border"]` |
| production | `m["p"]` (price vector), `m["out"]`, `m["surplus"]`, `sec.util`, `cal["uref"]`, `m["L_s"]` |
| `finance` | `m["cover12"]` (cover, for the crawl) |
| Levers | `rer.on`, `rer.crawl_on`, `rer.chi1`, `rer.chi2`, `rer.band`, `rer.res_target`, `rer.mu_min`, `rer.omega_u`, `rer.omega_spill`, `rer.psi_bar`, `rer.sigma_L`, `rer.lambda_L`, `rer.pi_star`, `rer.zeta`, `rer.ster_cap_gdp` |

## Outputs
| To | What |
|---|---|
| `market_trade` | `h["rer_q"]`, `h["rer_f"]` (read next month): export volume factor, investment shift |
| `market_trade`, production | `sec.employment`, `m["L_s"]` (composition); relative wages used in the wage bill |
| `dev.step` (`finance._devalue`) | `h["rer_q"]` (the RER gap trigger, `dev.rer_gap`) |
| `finance` | `m["E"]` and `m["border"]` when `E_crawl` is not 1 (off) |
| report | `m["rer"]` |

## Levers
Defaults from `sim/policy/params/core_v3.yaml`.

| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `rer.on` | 1 | switch | policy | channels run (0 = report only) |
| `rer.crawl_on` | 0 | switch | policy | managed crawl of the rate (off; canon question) |
| `rer.chi1`, `rer.chi2` | 0.3, 0.005 | x | calibration | crawl responses to NT inflation and to cover (Neon) |
| `rer.band` | 0.01 | share a month | calibration | crawl limit per month (estimate) |
| `rer.res_target` | 3.25 | months | calibration | target cover for the crawl |
| `rer.pi_star` | 0.003 | share a month | calibration | target NT inflation (about 4 percent a year, estimate) |
| `rer.mu_min` | 0.0 | share | calibration | tradable margin below which tradable investment stops (estimate) |
| `rer.omega_u` | 0.05 | x | calibration | NT wage drift per unit of utilisation (estimate) |
| `rer.omega_spill` | 0.04 | x | calibration | wage spillover to tradables (Neon 0.02-0.08) |
| `rer.psi_bar` | 1.05 | x | calibration | NT over tradable wage ratio where spillover acts (estimate) |
| `rer.sigma_L` | 1.5 | elasticity | calibration | labour reallocation (Neon 0.8-2.5) |
| `rer.lambda_L` | 0.03 | share a month | calibration | reallocation speed (Neon) |
| `rer.zeta` | 0 | share | policy | sterilisation of reserve inflows (off; canon question) |
| `rer.ster_cap_gdp` | 0.25 | share | calibration | cap on the sterilisation stock (Neon) |

## Calibration and data
- `w_nt` and `mu0` are read at the cutover from the output and surplus of the sectors (`calibrate`). Relative wages and the labour composition start at 1 (no shift at the cutover).
- Parameter values come from the Neon round 2 design (chi, omega_spill, sigma_L, lambda_L, zeta range). Values marked "estimate" in the lever notes have no source: `rer.band`, `rer.omega_u`, `rer.psi_bar`, `rer.mu_min`, `rer.pi_star`.
- No data files are read here.

## Tests
Not determined from the permitted sources. The design note and ASSUMPTIONS V3-56 say the off path (`rer.on` 0) reports q and mu_T only; the test files were not read.

## Known faults, held items and policy decisions
- **Policy decision (held):** `rer.crawl_on` and `rer.zeta` are off; canon question for the user (docstring; V3-56).
- **Engine fault (noted in GROWTH-CHECK-NEON.md line 25):** the nominal wage drift has no anchor. It moves with utilisation either side of 1 (`omega_u`) but does not return to the cutover, so it is not one-way as Neon intended. Held; not fixed here.
- **Estimate (held):** `rer.omega_u`, `rer.psi_bar`, `rer.mu_min`, `rer.band`, `rer.pi_star` have no source; logged in V3-56 as estimates.
- **Policy decision (held):** the remittance NT share (0.68 against 0.45) is a deviation that is dormant before 1973; canon-timed.
