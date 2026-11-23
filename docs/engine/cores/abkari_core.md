# abkari_core (`sim/kerala_sim/core_v3/abkari_core.py`)

**Switch:** `abkari.on` (default 1; 0 = the path before it, bit-identical; excise stays tm x kappa x the goods consumption of `fiscal.settle`).
**V3 numbers:** V3-258 (core), V3-262 (dry = 0 by default, canon), V3-263 n/a here. **Design source:** `collab/core-v3/NEW-CORES-R12.md` section 3, review points 5-6; Hydrogen round 12 item 3.

## Purpose
Models licensed and illicit liquor in Kerala: toddy, arrack and foreign liquor demand, prohibition by division (dated, default none), the illicit share, excise revenue against the 1961 schedule, toddy tappers, and methanol incidents. It feeds fiscal's excise line, the toddy bargaining unit in labour, and the excise and methanol outputs read by justice and health.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `hist["abkari"]["dry"]` | share | effective dry population share, moving toward the target |
| `hist["abkari"]["E"]` | workers | registered toddy tappers |
| `hist["abkari"]["deaths"]`, `["incidents"]` | cumulative | methanol deaths and incidents |
| `hist["abkari"]["events"]` | list | event records (currently unused by the step) |
| `hist["abkari"]["dry"]` at cutover | `dry0` | the 1961 dry share (default 0) |
| `self.b0`, `self.b1`, `self.b2` | scalars | illicit-share logit intercept and slopes, solved at the cutover |
| `self.base` | dict | demand, licensed and illicit volumes at the cutover (indexing base) |
| `self.kappa_m`, `self.lam_m0` | scalars | methanol incident rate constant and its cutover monthly rate |
| `self.w_div` | 5-vector | division population weights for the dry-share lookup |

## Model
- **Isoelastic (constant-elasticity) demand** `Q_j = q0_j pop ridx^eta_j p_j^(-eps_j)`: the standard constant-elasticity form, with income and price elasticities as levers. Ad hoc in its specific form.
- **Logit illicit share** `s_ill = sig(b0 + b1 (p_A - p_ill) - b2 enf)`: a logistic link of the licensed-arrack price gap and enforcement. Source: Neon round 12 section 3.
- **Linear rate-limited ramp** for the dry share: moves toward its target by at most 1/`ramp_months` a month (licensed shops open over the auction cycles). Partial adjustment with a fixed step.
- **Poisson draws** for methanol incidents and per-incident deaths (ensemble mode only, `sim.rng("abkari")`); the plain run uses expected values.
- **Ad hoc rules:** the dry illicit rule `sigma_proh (Q_A + 0.6 Q_T)(1 - 0.35 enf)` (constants 0.6 and 0.35 hard-coded, not levers), the wet illicit volume `s_ill (Q_A + 0.5 Q_T)` (0.5 hard-coded), the per-litre duty-and-kist index `r`, the crackdown paradox `lambda ~ (1 + theta_crack enf)`, and the excise revenue index `R`.

## How it works (each month; yearly steps marked)
1. **Price** (`_month`): `p_j = cs_j cpi + ds_j tau_j + (1 - cs_j - ds_j) cpi`, where `cs` = `abkari.cost_sh`, `ds` = `abkari.duty_sh`, `tau` = `abkari.duty_rel`, `cpi` = CPI index from `cpi_hist` over `state.cal.cpi_ref`.
2. **Demand**: `Q_j = q0_j x pop_idx x ridx^eta_j x p_j^(-eps_j)`, with `q0` = `abkari.q0`, `pop_idx` = persons against cutover, `ridx` = `gdp_ridx`, `eta` = `abkari.eta`, `eps` = `abkari.eps`.
3. **Dry share** (`step`): target = division-weighted `abkari.dry`; `dry += clip(target - dry, -1/ramp_months, 1/ramp_months)` (`abkari.ramp_months`).
4. **Illicit share (wet)**: `p_ill = abkari.p_ill x cpi`; `s_ill = sig(b0 + b1 (p_A - p_ill) - b2 enf)`, with `b0 = logit(s_ill_wet) - b1 (1 - p_ill) + b2 enf0`, so `s_ill = abkari.s_ill_wet` at the cutover.
5. **Licensed volume**: `QL_j = (1 - dry) Q_j (1 - s_ill)`.
6. **Illicit volume**: `QI = (1 - dry) s_ill (Q_A + 0.5 Q_T) + dry sigma_proh (Q_A + 0.6 Q_T)(1 - 0.35 enf)`, with `sigma_proh` = `abkari.sigma_proh`, `enf` = `abkari.enforcement`.
7. **Duty and kist per litre**: `r = (ds tau + (1 - cs - ds) 0.5 cpi) / (ds + (1 - cs - ds) 0.5)`.
8. **Excise revenue index**: `R = sum_k rev_w_k (QL_j / QL_j0) r_j` over arrack, toddy, foreign (`abkari.rev_w`). Reference `R_ref` is the same with dry frozen at `dry0`; the multiplier `mult = R_actual / R_ref` is written to `sim.m["abkari_exc"]` and scales fiscal's excise line (`fiscal.settle`). It is 1.0 at the cutover.
9. **Methanol**: `lambda = kappa_m QI (1 + theta_crack enf)`, with `kappa_m = lam_m0 / (QI_0 (1 + theta_crack enf0))` and `lam_m0 = abkari.meth_per_decade_dry / 120`. Plain run: deaths = lambda x `abkari.meth_deaths`. Ensemble: `k ~ Poisson(lambda)` incidents, deaths = sum of `k` Poisson(`meth_deaths`) draws.
10. **Tappers**: `E = (QL_T / QL_T0) x abkari.tappers0`. If `labour.on` is set, the toddy unit's share becomes `share0 x E / E0` (`labour_core`).
11. **Outputs**: `sim.m["abkari"]` (dry, mult, QL and QI indices, s_ill, tappers, methanol lambda and deaths, `excise_cases = QI index x enf`).

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| `state.hist["cpi_hist"]`, `state.cal["cpi_ref"]` | CPI index for prices |
| `state.hist["gdp_ridx"]` | real income index for demand |
| `state.cells.persons` | population index |
| `labour.on`, `labour.units["toddy"]` | toddy bargaining unit share |
| levers `abkari.*` (21 named; see Levers) | demand, duty, enforcement, dry share, methanol |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| `fiscal.settle` | `sim.m["abkari_exc"]` (excise multiplier) |
| `labour_core` | toddy unit share, via `E` (`state.hist["abkari"]["E"]`) |
| justice | `sim.m["abkari"]["excise_cases"]` |
| health | `sim.m["abkari"]["meth_deaths"]`, `meth_deaths_cum` |
| state | `state.hist["abkari"]` (dry, E, deaths, incidents) |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `abkari.on` | 1 | switch | calibration | 0 = bit-identical to pre-core path |
| `abkari.dry` | 0 everywhere | share by division | policy | dated prohibition lever (V3-262, canon: no prohibition by default) |
| `abkari.ramp_months` | 24 | months | calibration | shop-opening ramp for a dry change |
| `abkari.duty_rel` | [1.0, 1.0, 1.0] | x | policy | duty against the 1961 schedule (toddy, arrack, foreign) |
| `abkari.enforcement` | 0.45 | index 0-1 | policy | excise enforcement intensity |
| `abkari.eta` | [0.3, 0.6, 1.2] | elasticity | calibration | income elasticity (GUESS) |
| `abkari.eps` | [0.4, 0.6, 0.8] | elasticity | calibration | price elasticity (GUESS) |
| `abkari.q0` | [1.5, 1.0, 0.1] | index | calibration | cutover demand (GUESS) |
| `abkari.cost_sh` | [0.30, 0.25, 0.30] | share | calibration | cost share of retail price (GUESS) |
| `abkari.duty_sh` | [0.15, 0.45, 0.55] | share | calibration | duty share of retail price (GUESS) |
| `abkari.b1` | 2.0 | logit | calibration | illicit share slope on price gap (GUESS) |
| `abkari.b2` | 1.5 | logit | calibration | illicit share fall per enforcement unit (GUESS) |
| `abkari.p_ill` | 0.6 | x | calibration | illicit price against licensed arrack (GUESS) |
| `abkari.s_ill_wet` | 0.22 | share | calibration | wet illicit share at cutover (Neon band 15-30%) |
| `abkari.sigma_proh` | 0.7 | share | calibration | dry demand met illicitly (GUESS; Neon band 55-80%) |
| `abkari.rev_w` | [0.48, 0.37, 0.15] | share | calibration | excise revenue weights (estimate from 1970-71 heads) |
| `abkari.theta_crack` | 0.5 | x | calibration | methanol rise per enforcement unit (GUESS) |
| `abkari.meth_per_decade_dry` | 4.4 | incidents/decade | calibration | cutover methanol incidents (estimate) |
| `abkari.meth_deaths` | 25.0 | deaths | calibration | deaths per incident (Neon band 15-40) |
| `abkari.tappers0` | 38500 | workers | calibration | registered tappers, 1961 (estimate) |

## Calibration and data
The cutover values come from Neon round 12 section 3 and Hydrogen round 12 item 3. Values marked GUESS (elasticities, cost and duty shares, logit slopes, illicit price, `sigma_proh`, the revenue weights' 1970-71 basis, `theta_crack`) are estimates, not sourced figures. The tapper count (38,500) is an estimate from the 1961 census and 56,200 in 1971 per Hydrogen. The methanol base (4.4 incidents a decade) is derived from the roughly 110 hooch deaths over 1957-66 at about 25 deaths an incident. The Act of 1967 (dry lift in the Malabar, Canara and four Travancore taluks, V3-262) is the only dated real prohibition change in the lever file.

## Tests
`sim/tests/test_core_v3_abkari.py`:
- `test_off_is_the_old_line`: switch off reproduces the old excise line.
- `test_cutover_neutral`: at the cutover the multiplier is 1 and volumes match the base.
- `test_no_prohibition_by_default_and_ratio_is_one`: dry = 0 by default and the ratio is 1 (V3-262).
- `test_a_dry_division_cuts_licensed_volume_and_revenue_and_raises_illicit`: dry lever cuts licensed volume and revenue, raises illicit.
- `test_excise_share_of_assessed_taxes_in_neons_bands`: excise share in Neon's bands.
- `test_no_licensed_trade_in_dry_districts`: no licensed trade where dry.
- `test_methanol_in_bands_and_keyed`: methanol incidents and deaths in band.
- `test_crackdown_paradox`: enforcement raises methanol incidents.
- `test_ensemble_balances`: ensemble-mode draws balance.

## Known faults, held items and policy decisions
- **Policy decision:** no prohibition by default (dry = 0 everywhere; V3-262, canon). The 1967 dry lift is a dated lever, not a default.
- **Engine fault (hard-coded constants):** the dry illicit rule uses constants 0.6 (toddy weight), 0.35 (enforcement offset) and the wet illicit rule uses 0.5 (toddy weight). These are not levers. Source: `abkari_core.py` lines 65-66. Logged here for the builds file, not changed.
- **Bug candidate (minor):** `sim.m["abkari"]["licensed_dry"]` is `0.0 if dry >= 1.0 else None`, so it is `None` for all normal values; it is written but not read in this file. Source: `abkari_core.py` line 110.
- **Held (from facts sheet):** arrears of the kist (published only); households' liquor spending (inside good 5); politics' prohibition lobby; the district split inside divisions; the state-capacity core's enforcement is not read (V3-258 held).
- Source for held items: V3-258, V3-262 in `collab/core-v3/ASSUMPTIONS.md`; design notes in `collab/core-v3/NEW-CORES-R12.md`.
