# hartals_core (`sim/kerala_sim/core_v3/hartals_core.py`)

**Switch:** `hartals.on` (default 1; 0 = nothing computed here reaches another core, labour's strike loss stays as it is, bit-identical).
**V3 numbers:** V3-255 (see `collab/core-v3/ASSUMPTIONS.md`); V3-261 for the justice posture hook. **Design source:** Neon round 12 section 5 (review points 3, 5, 9, 10) and Hydrogen round 12 item 5 (`collab/core-v3/NEW-CORES-R12.md`).

## Purpose
Models hartals (statewide bandhs) and the strike climate as two unrest stocks: a strike reputation built from labour's strike and lockout days, and a hartal risk built from community events. It turns them into lost production days by sector, a domestic hurdle premium on investment, and firm entry and exit in footloose sectors. The FDI core reads the same two stocks.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `hist["hartals"]["rep_x"]` | scalar, days per 1,000 organised workers a year | strike reputation: excess over normal (hysteresis stock) |
| `hist["hartals"]["risk"]` | scalar, hartal days a month / day_scale | EWMA hartal risk |
| `hist["hartals"]["risk_rel"]` | scalar | risk minus its cutover level |
| `hist["hartals"]["mil"]`, `mil_ftz` | days per 1,000 a year | reputation level and its free-trade-zone version |
| `hist["hartals"]["N"]` | 13 vector, index | firm count by sector, clipped to [0.3, 1.5] |
| `hist["hartals"]["lost"]` | 13 vector, share | lost-day share by sector (used by production) |
| `hist["hartals"]["n_mult"]` | 13 vector | N^n_elast, output multiplier for footloose sectors |
| `hist["hartals"]["rho_bar"]` | scalar, rate | output-weighted hurdle premium |
| `hist["hartals"]["days"]` | days a month | statewide hartal days this month |
| `hist["hartals"]["mand0"]` | mandays | labour mandays at the first month (the scale for S) |
| `self.roic0`, `self.risk0`, `self.ev0` (object) | rate, risk, events | cutover ROIC by sector, cutover risk, cutover expected events |

## Model
- **Hysteresis unrest stock** (`rep_step` from `fdi_core.py`, shared with the FDI core): x = max(0, S - normal (1 + band)); R' = R + up max(0, x - R) - dn max(0, R - x). Source: Neon review point 9. The stock rises towards unrest above the normal band and decays only when above the target; below the band it is not raised.
- **Exponentially weighted moving average** for hartal risk: risk' = lambda risk + (1 - lambda) days / day_scale. Source: Neon review point 5 (faster decay, no curb).
- **Expected-value event model** (plain run): days = days0/12 x clip(1 + gain (ev / ev0 - 1), 0, 6). In an ensemble, days = days0/12 + event_days x (campaigns + identity protests fired) (ensemble draws from facades).
- **Linear vulnerability loss** by sector: lost_s = clip(phi_s x excess / d_work, -0.2, 0.6), where excess = days - days0/12, and phi_s is cut by 40 percent (x 0.6) in essential-service sectors when the act is in force.
- **Linear hurdle premium**: rho = beta_r (w_strike x rep_x / sd + w_risk x risk_rel), floored at 0, less industrial_offset per sector; rho_bar is its output-weighted mean. Lowers the Kaleckian investment multiple through `invest.eps_r` (as an interest-rate-like term).
- **Entry and exit, partial adjustment** (ad hoc rule, footloose sectors only): e = (ROIC - ROIC0) - rho_s - psi_wage max(0, lab_w - 1); dN = N (theta_in max(0, e) - theta_out max(0, -e)) x footloose; N clipped to [0.3, 1.5]. Output multiplier n_mult = N^n_elast.
- **Police posture scaling** (V3-261): days x max(0, 1 + posture_gain (posture - 1)) when justice is on; posture is last month's value.

## How it works (each month; yearly steps marked)
1. **Gate.** If `hartals.on` <= 0, return (no state written).
2. **Base days.** d0 = days0 / 12. Days per the three cases in Model: no facades (days = d0); ensemble (days = d0 + event_days x (campaigns + identity_fired)); plain (expected events against the first-month level, clipped to 0 to 6 x d0 with gain).
3. **Police posture.** days <- days x max(0, 1 + posture_gain (post - 1)) if justice is on.
4. **Excess.** excess = days - d0.
5. **Strike reputation.** S = normal x mandays_m / mand0 (labour's monthly mandays scaled to the first month; S = normal if labour is absent). rep_x <- rep_step(rep_x, S, normal, up, dn, band). mil = normal + rep_x; mil_ftz = normal + rep_x (0.3 + 0.7 (1 - ucurb)) if the FTZ is open, else mil.
6. **Hartal risk.** risk <- lambda risk + (1 - lambda) days / day_scale; risk_rel = risk - risk0.
7. **Lost-day share.** lost_s = clip(phi_s (x 0.6 if act and essential) excess / d_work, -0.2, 0.6) (stored in `hist.lost`; production combines it with labour's strike share, applied once there).
8. **Hurdle premium.** rho = beta_r (w_strike rep_x / sd + w_risk risk_rel) (w_strike = 0 by default); rho_s = max(rho, 0) - industrial_offset; rho_bar = sum(rho_s output) / sum(output).
9. **Entry and exit** for footloose sectors: ROIC = surplus / (k_out x cap); e as in Model; N updated and clipped (step 9 of the Model).
10. **Published.** `m["hartals"]`: days, excess_days (also stored as `lost_days`, but it holds excess days, not a share), mil, mil_ftz, risk, risk_rel, lost, rho, rho_bar, N, police_posture, emits (protest days when justice is on), strike_S, rep_x.

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| m["labour"] | `mandays_m` (labour's strike mandays) |
| m["lab_w"] | sector union wage factor (for the exit signal) |
| m["society_facades"] | `campaigns`, `identity_fired` (ensemble); `exp_campaigns`, `exp_protests` (plain) |
| m["justice"] / state.hist["justice"] | `posture` (V3-261) |
| sec | `surplus`, `cap`, `output` (ROIC, weights) |
| levers | all `hartals.*`, `fdi.mil.*`, `fdi.k_out`, `fdi.ftz`, `fdi.ftz.ucurb`, `essential_services_act`, `justice.on` |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| production | `hist["hartals"]["lost"]` (lost-day share by sector, combined once with labour's share, one month lag); `n_mult` (footloose output) |
| Kaleckian investment | `rho_bar` (hurdle premium through `invest.eps_r`) |
| FDI core | `mil`, `mil_ftz`, `risk_rel` (hist["hartals"]) |
| justice | `m["hartals"]["emits"]` (protest days) |
| sim.m | `m["hartals"]` (published detail) |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `hartals.on` | 1 | switch | policy | 1 = the core runs |
| `hartals.days0` | 2.5 | days a year | calibration | statewide hartal and bandh days at cutover (Hydrogen item 5: 2.4 a year in 1960-69; estimate) |
| `hartals.d_work` | 26 | days | calibration | workdays a month |
| `hartals.day_scale` | 3.0 | days | calibration | hartal days a month that equal a risk signal of 1 (GUESS) |
| `hartals.lambda` | 0.92 | a month | calibration | risk EWMA memory (Neon) |
| `hartals.gain` | 1.0 | x | calibration | elasticity of days to community events in a plain run (GUESS) |
| `hartals.event_days` | 1.5 | days | calibration | hartal days added per campaign or protest in an ensemble month (GUESS) |
| `hartals.phi` | per sector (for example 0.15 to 0.90) | share by sector | calibration | output vulnerability to a hartal day (Neon ranges) |
| `hartals.essential_mask` | 13-sector 0/1 | by sector | calibration | sectors covered by the essential services act |
| `hartals.essential_services_act` | 0 | 0/1 | policy | 1 cuts vulnerability by 40 percent in covered sectors |
| `hartals.footloose` | 13-sector 0/1 | by sector | calibration | sectors whose firms can close or relocate |
| `hartals.n_elast` | 0.3 | x | calibration | output elasticity to firm count (GUESS) |
| `hartals.theta_in` | 0.004 | a month | calibration | entry per unit of ROIC over hurdle (GUESS) |
| `hartals.theta_out` | 0.01 | a month | calibration | exit per unit of hurdle over ROIC (GUESS) |
| `hartals.psi_wage` | 0.5 | x | calibration | weight of union wage gap in exit signal (GUESS) |
| `hartals.beta_r` | 0.08 | rate | calibration | hurdle premium per unit of unrest signal (Neon: 800 bps at 1) |
| `hartals.w_strike` | 0.0 | x | policy | weight of strike reputation in the premium; 0 because labour's inv_drag already carries it (no double count) |
| `hartals.w_risk` | 1.0 | x | policy | weight of hartal risk in the premium |
| `hartals.industrial_offset` | 0.0 | rate | policy | incentive offsetting the premium for domestic firms |
| `hartals.posture_gain` | 0.5 | slope | calibration | police posture effect on hartal days (V3-261, GUESS) |
| `fdi.mil.normal` | 450 | days per 1,000 a year | calibration | Kerala's normal strike intensity, 1957-61 mean (shared with FDI) |
| `fdi.mil.sd` | 300 | days per 1,000 a year | calibration | one SD across sites (shared with FDI) |
| `fdi.mil.up` | 0.25 | a month | calibration | reputation rise rate (Neon lambda_up) |
| `fdi.mil.dn` | 0.025 | a month | calibration | reputation decay rate (Neon lambda_dn) |
| `fdi.mil.band` | 0.25 | share | calibration | band above normal that does not raise reputation (review point 9, GUESS) |
| `fdi.ftz`, `fdi.ftz.ucurb` | 0, 0 | 0/1, index | policy | FTZ open and union curb (offsets reputation in FTZ) |
| `fdi.k_out` | 2.0 | years | calibration | capital over a year's output (for ROIC) |
| `justice.on` | 1 | switch | calibration | justice core on (posture hook and emits) |

Dated changes: none recorded in the facts sheet.

## Calibration and data
- `days0` = 2.5 a year (Hydrogen item 5: about 24 hartal days in 1960-69, which is 2.4 a year). The docstring says 2.4 and the lever is 2.5; this is minor drift and the lever is the value used. The estimate is flagged E.
- `normal` = 450 and `sd` = 300 days per 1,000 organised workers a year (1957-61 mean; SD from the 1960-85 table, which runs 0 to 1,190); the Neon source puts Kerala at 3 to 4 times Malaysia's 112 to 145.
- Cutover ROIC (`roic0`), `risk0` and `ev0` are read at the cutover.
- GUESS: `day_scale`, `event_days`, `gain`, `theta_in`, `theta_out`, `psi_wage`, `n_elast`, `band`, and `phi` where not taken from Neon.

## Tests
`sim/tests/test_core_v3_hartals.py` (10 tests): `test_off_publishes_nothing`; `test_cutover_is_neutral`; `test_risk_stays_at_its_start_with_baseline_hartal_days`; `test_a_hartal_wave_costs_output_by_sector_vulnerability`; `test_wave_raises_risk_premium_and_lowers_fdi`; `test_footloose_firms_exit_others_stay`; `test_ftz_curb_offsets_the_strike_reputation_not_the_risk`; `test_justice_hooks_are_neutral_when_justice_is_off_and_live_when_on`; `test_lost_days_enter_production_once`; `test_ledger_balances`.
Also covered by `sim/tests/test_core_v3_r12cores.py` (switch-off paths for `hartals.on` and the others).

## Known faults, held items and policy decisions
- Bug (doc drift): the docstring says 2.4 hartal days a year; `hartals.days0` is 2.5. Lever value is used. Note only.
- Bug (naming, minor): `m["hartals"]["lost_days"]` holds excess days, not a lost share. Production uses `hist["hartals"]["lost"]`. Check consumers before renaming.
- Held (docstring): the district split (the state is one district), riot days, property-damage repair, layoffs from exits to labour, politics' disruption fatigue.
- Held (docstring): justice hooks are neutral in the sense that posture is 1.0 when justice is off, and no clash or arrest emits are produced.
- Policy decision: `hartals.w_strike` = 0 (labour's inv_drag already carries the strike reputation; point 5 leaves the weights as a lever).
- Policy decision: `hartals.essential_services_act` = 0 and `industrial_offset` = 0 (no act and no offset by default).
- Held (FDI): the FDI capacity fault G1 (completed capital only moves the ownership share) is in `fdi_core.md`; this core does not depend on it for the hartal stocks.
