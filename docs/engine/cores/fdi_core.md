# fdi_core (`sim/kerala_sim/core_v3/fdi_core.py`)

**Switch:** `fdi.endo.on` (default 1; 0 = the V3-95 hand-set path, `fdi.lakh_pa` and `fdi.repat` x stock, bit-identical).
**V3 numbers:** V3-253 (see `collab/core-v3/ASSUMPTIONS.md`); cites V3-95 and V3-242 (the facts sheet reports no ASSUMPTIONS entry found for either). **Design source:** `collab/core-v3/FDI-RESPONSE.md` (Neon Prompt C; Neon review points 4, 8, 9; Hydrogen round 12 item 8 for the rival table).

## Purpose
Makes foreign direct investment in Kerala respond to conditions: each month a regional pool of export-oriented manufacturing FDI (US and Japan) is split across Kerala and six rivals by a conditional logit on wages, tax, incentives, equity friction, exchange rate, inflation, strike reputation, political stability and agglomeration. Approved commitments pass through a backlog, disbursement, work in progress and completed capital. Profit is split into reinvestment and remittance; footloose export firms can exit; rivals adjust their tax offsets.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `pipe["B"]` | 13 vector, Rs lakh | approved commitments not yet disbursed (backlog) |
| `pipe["WIP"]` | 13 vector, Rs lakh | disbursed capital not yet completed |
| `pipe["K"]` | 13 vector, Rs lakh | completed foreign capital (the only part that enters ownership) |
| `pipe["cum_*"]` | 13 vector, Rs lakh | cumulative commitments, disbursements, reinvestment, depreciation, exits, cancellations |
| `f["c"]` | logit points | Kerala's calibrated constant (derived at the cutover) |
| `f["off"]` | 6 vector, rate | rival tax offsets (tax competition) |
| `f["tauK"]` | list | history of Kerala's effective export-class tax, for the 12-month lag |
| `f["pol_shock"]` | 0 to 0.9 | sale shock to political stability (decays) |
| `f["rep_x"]`, `f["mil"]`, `f["mil_prev"]` | days per 1,000 a year | strike reputation (own copy when hartals is off, else read from hartals) |
| `f["pol_prev"]` | index | last month's POL, for the cancellation term |
| `f["inf"]` | index | infrastructure gate (port term and infra.rho_ind), 0.05 to 1 |
| `f["mand0"]`, `f["S"]` | mandays, days | first-month labour mandays and this month's strike scale |
| `q0`, `q_ok`, `cap0` (object) | productivity, flags, capacity | cutover output per worker, sectors with a valid cutover value, cutover capacity |

## Model
- **Conditional (multinomial) logit site choice** (Kerala against six rivals, by sector class): share_s = Gamma x exp(V_K + c) / (exp(V_K + c) + sum_j exp(V_j)). Source: Neon Prompt C. The sign convention is V = -bw ln RULC - bt tau_eff + be EXP + bz FTZ_eff - beq EQ - bfx ln(REER/100) + binf ln INF - bL MIL/sd + bP POL + bA ln(1 + Kf/Kbar) (Kerala); rivals use the same form with their own anchored values and no Kf term.
- **Logistic gates** on the investability gate: Gamma = logistic(POL; 0.35) x logistic(INF; 0.30) x (1 - fxban), with logistic(x; m) = 1 / (1 + exp(-15 (x - m))) (k = 15 in the code).
- **Constant calibration by bisection** (ad hoc rule, derived at the cutover): c is solved so the 48-month disbursement through the backlog, with frozen 1961 conditions and no cancellation, equals `fdi.calib_target` x 4 (V3-95's 1962-65 path: 40 lakh a year).
- **Pipeline stock-flow** (Neon B): B' = B - gd B - chi B + C; WIP' = WIP - gg WIP + gd B + RE; K' = K - delta K + gg WIP - ex; ex = min(kdiv K, K - delta K). Partial conversion and depreciation are linear.
- **Present-value effective tax** (annuity over H = 120 months; `tau_eff`): tau = stat x (1 - theta x frac), frac = (1 - (1 + rho)^-h) / (1 - (1 + rho)^-H), h = min(holiday months, H). Source: Neon A.
- **Reputation with hysteresis** (`rep_step`, shared with hartals): x = max(0, S - normal (1 + band)); R' = R + up max(0, x - R) - dn max(0, R - x). Source: Neon review point 9.
- **Cancellation, linear in shocks** (ad hoc rule): chi = clip(chi_mil max(0, dMIL)/sd + chi_pol max(0, POL_prev - POL)/0.1, 0, 0.5).
- **Footloose exit, linear in excess ULC** (ad hoc rule with a cap): kdiv = clip(kappa (RULC_K / ((1 + mu) min_j ULC_j) - 1)+, 0, exit.max); the exit is paid in foreign exchange.
- **Reinvestment share, linear logit** (ad hoc rule): r = clip(r0 + psi1 (V_K - mean V_rivals) - psi3 (1 - POL) - capctrl psi4, 0, 0.85). Profit: RE = r x profit, remittance REM = (1 - r) x profit + leak x profit (transfer-pricing leak where the zone's tax is above the home rate).
- **Ownership share**: omega = clip(K / kval, 0, 1), kval = k_out x 12 x cap (floored at kval_floor x mean). Profit = own.payout x omega x surplus.
- **Tax competition, partial adjustment with a 12-month lag** (Neon): offset_j' = clip(offset_j + comp.phi max(0, (tab_j - offset_j) - tau_K(t-12)), 0, comp.max).
- **Political shock** (ad hoc rule): a sale with price multiple m lowers POL by sale_shock x clip(1 - m / mult_ok, 0, 1); the shock decays at `fdi.pol.recover` (exp(-recover) per month) and is capped at 0.9.
- **Port term** (logistic, infrastructure gate): port = 1 / (1 + exp(port_kappa (util - 0.85))); inf = clip(min(rho_ind, port), 0.05, 1).
- **Productivity and rulc**: rulc = ulc0 x wage index x (1 + s_emp) / (E x q_idx), ulc0 = wage_usd0 x HOURS / prod0.

## How it works (each month; yearly steps marked)
1. **Politics (in `pre`).** pol_shock decays; any own.sale dated this month adds its shock.
2. **Kerala determinants (`_terms`).** tau_c from tau_eff; tau = tau_c[0] for export sectors, tau_c[1] otherwise; eq = max(fdi.eq, clip((1 - capk)/0.6, 0, 1)), with capk = own.cap when own.on and 1 otherwise; ftz_eff = ftz x qadm x (0.35 + 0.65 ucurb); pol = clip(fdi.pol (1 - pol_shock), 0, 1), less risk_pol x risk_rel / 0.1 when hartals is on; mil from hartals (mil_ftz for export sectors when the zone is open; else mil).
3. **Kerala logit.** V_K = kerala_V(determinants) + c + const_adj.
4. **Rivals.** rival_V at year t: for each rival j and class c, V_jc = -bw ln ulc_j - bt tau_jc + be exp_j + bz ftz_jc - beq eq_j - bfx ln(reer_j/100) + binf ln inf_j - bL strike_j/sd + bP pol_j + bA agg_j, with tau_jc = tau_eff(max(0, tax_j - off_j), theta_c, hol_j, rho_m) and ftz_jc from the rival's zone open date (epz), qadm and ucurb. ulc_j = wage_j x HOURS / prod_j.
5. **Share and commitments.** den = exp(V_K) + sum_j exp(V_jc); share = Gamma exp(V_K) / den with Gamma = logistic(pol) logistic(inf) (1 - fxban); C_s = share_s x pool(t) x E, with pool(t) = (US + Japan pool, interpolated) / 12 x LAKH_PER_USDM x fdi.pool.scale x fdi.pool.sector_s.
6. **Pipeline rates.** gd_s, gg_s, delta_s are class-weighted (export or home-market, by `fdi.export_class`).
7. **Cancellation.** chi_s as in Model (dMIL from the strike reputation change over sd; dPOL from the fall in POL over 0.1).
8. **Footloose exit.** ratio = rulc / ((1 + exit.mu) min_j ULC_j); kdiv = clip(kappa (ratio - 1)+, 0, exit.max) (export class only; kappa is 0 for the home-market class).
9. **Profit and split.** omega = clip(K / kval); profit = own.payout x omega x surplus; V_bar = log mean exp(rival V); r as in Model; RE = r profit; REM = (1 - r) profit + leak profit.
10. **Pipeline step** (`pipeline_step`): D = gd B; B' = B - D - chi B + C; WIP' = WIP - gg WIP + D + RE; K' = K - delta K + gg WIP - ex, with ex = min(kdiv K, K - delta K) (see Model).
11. **Tax competition.** tauK history appended with Kerala's export-class effective tax; once 13 months are stored, each rival's offset moves by comp.phi x max(0, (tab_j - off_j) - tauK(t - 12)), clipped to [0, comp.max].
12. **Published.** `m["fdi_in"]` = sum D (the BoP inflow "transfer:fdi"); `m["fdi_repat"]` = sum REM ("transfer:fdi_repat"); `m["fdi_exit"]` = sum ex ("transfer:fdi_exit"); `m["fdi_endo"]` = True; `m["fdi"]` = detail (C, D, K, WIP, B, omega, RE, exit, share, gate, V_K, mil, pol, inf, tau, rulc, ratio, chi, r, offsets, holiday_cost_held (held, not posted), kf_total, wip_total, b_total).
13. **After (end of month, `after`).** S = normal x mandays_m / mand0 (from labour; normal if labour is absent). When hartals is off, rep_x <- rep_step(rep_x, S, normal, up, dn, band) and mil = normal + rep_x; when hartals is on, mil is read from hartals. inf = clip(min(infra.rho_ind, port(port_util)), 0.05, 1).

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| sec (state) | `output`, `employment`, `price`, `cap`, `surplus` |
| state.hist | `wi` (wage index), `rer_q` (real exchange index), `fdi` (own) |
| m["E"] | rupee exchange rate (pool conversion, rupee terms) |
| m["labour"] | `mandays_m` (strike scale) |
| m["hartals"] / state.hist["hartals"] | `mil`, `mil_ftz`, `risk_rel` (when hartals.on) |
| m["infra"] | `port_util`, `rho_ind` (infrastructure gate) |
| own.* | `own.on`, `own.sale` (sale rows), `own.cap`, `own.payout`, `own.price_mult` |
| levers | all `fdi.*`, `fdi.rival.<name>` (anchored per rival), `fdi.beta.*` (per class), `infra.port.u0` |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| finance (BoP) | `m["fdi_in"]` (ledger "transfer:fdi"), `m["fdi_repat"]` ("transfer:fdi_repat"), `m["fdi_exit"]` ("transfer:fdi_exit") |
| ownership layer | `pipe["K"]` as omega (the profit split); the sector capacity is NOT changed (see Known faults, G1) |
| hartals | none (hartals imports only `rep_step` from this file; this core reads hartals' stocks) |
| sim.m | `m["fdi"]`, `m["fdi_endo"]` |
| state.hist | `fdi` (pipeline, offsets, pol_shock, reputation, c, calibration record) |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `fdi.endo.on` | 1 | switch | policy | 1 = endogenous FDI; 0 = V3-95 path |
| `fdi.calib_target` | 40 | lakh a year | calibration | 1962-65 mean FDI target for the cutover constant (V3-95) |
| `fdi.const_adj` | 0 | logit points | policy | dated scenario shift of Kerala's constant (+1 = e times the odds) |
| `fdi.pool` | US and Japan table, 1960 to 1985, USD million a year | USD million | calibration | regional pool of manufacturing FDI (Hydrogen item 8); flat after 1985 |
| `fdi.pool.scale` | 1 | x | policy | global shift in offshoring |
| `fdi.pool.sector` | 13-sector shares (factories 0.55; other traditional 0.12) | share | calibration | sector shares of the pool (GUESS) |
| `fdi.export_class` | 13-sector 0/1 | by sector | calibration | export-oriented class (footloose, zone-eligible) |
| `fdi.gd` | [0.12, 0.06] | a month | calibration | approval-to-disbursement rate, [export, home] (Neon) |
| `fdi.gg` | [0.14, 0.10] | a month | calibration | WIP to completed capital (Neon) |
| `fdi.delta` | [0.012, 0.004] | a month | calibration | depreciation of foreign capital (Neon; GUESS for home) |
| `fdi.chi_mil` | 0.15 | share | calibration | backlog cancellation per SD of reputation rise (GUESS) |
| `fdi.chi_pol` | 0.30 | share | calibration | backlog cancellation per 0.1 POL fall (GUESS) |
| `fdi.exit.kappa` | [0.02, 0] | a month | calibration | exit per unit of ULC excess (export; home 0) (GUESS) |
| `fdi.exit.mu` | 0.25 | share | calibration | ULC band before exit (Neon 15 to 35 percent by sector) |
| `fdi.exit.max` | 0.03 | a month | calibration | monthly exit cap (GUESS) |
| `fdi.r0` | 0.35 | share | calibration | base reinvestment share (GUESS; Neon 0 to 0.85) |
| `fdi.psi1` | 0.03 | share | calibration | reinvestment per logit point of attractiveness (GUESS) |
| `fdi.psi3` | 0.30 | share | calibration | reinvestment lost per unit instability (GUESS) |
| `fdi.psi4` | 0.40 | share | calibration | reinvestment lost under capital controls (GUESS) |
| `fdi.capctrl` | 0 | 0/1 | policy | capital controls on profit (GUESS lever) |
| `fdi.hol.months` | 0 | months | policy | tax holiday for eligible profit |
| `fdi.hol.theta` | [1.0, 0.4] | share | calibration | eligible profit share, [export, home] (GUESS) |
| `fdi.tax.stat` | 0.5 | rate | policy | statutory tax on foreign profit (Neon 1961) |
| `fdi.tau_home` | 0.35 | rate | calibration | home tax rate over which transfer pricing pays (GUESS) |
| `fdi.tp_leak` | 0.15 | share | calibration | zone profit leak through transfer pricing (Neon 10 to 20 percent) |
| `fdi.rho_m` | 0.01 | a month | calibration | discount rate for tau_eff (GUESS) |
| `fdi.comp.phi` | 0.03 | a month | calibration | rival tax-cut speed (Neon 0.03 to 0.08; 12-month lag) |
| `fdi.comp.max` | 0.12 | rate | calibration | largest rival tax cut (GUESS) |
| `fdi.eq` | 0.75 | index | policy | equity and licensing friction (raised by own.cap) |
| `fdi.exp` | 0.02 | share | policy | export incentive (cap 0.25) |
| `fdi.pol` | 0.75 | index | policy | political stability (GUESS) |
| `fdi.pol.sale_shock` | 0.45 | share | calibration | POL fall from a zero-multiple sale (Neon -0.35 to -0.5) |
| `fdi.pol.mult_ok` | 5.0 | x | calibration | multiple above which a sale is no shock |
| `fdi.pol.recover` | 0.03 | a month | calibration | sale-shock decay (GUESS) |
| `fdi.risk_pol` | 0.15 | share | calibration | POL fall per 0.1 of hartal risk over its cutover level (GUESS) |
| `fdi.reer0` | 150 | index | calibration | 1961 real exchange rate, 1980 = 100 (GUESS) |
| `fdi.k.prod0` | 1150 | USD a worker | calibration | 1961 manufacturing value added a worker (GUESS) |
| `fdi.k.wage_usd0` | 0.13 | USD an hour | calibration | 1961 manufacturing wage (GUESS) |
| `fdi.s_emp` | 0 | rate | policy | employer levy in ULC (0 until a provident fund exists) |
| `fdi.kbar` | 0.05 per sector | share | calibration | agglomeration scale of foreign capital (GUESS) |
| `fdi.kval_floor` | 0.05 | share | calibration | minimum sector size for the ownership share (GUESS) |
| `fdi.port_kappa` | 12 | slope | calibration | port term slope at 85 percent utilisation (GUESS) |
| `fdi.fxban` | 0 | 0/1 | policy | foreign-exchange ban closes the gate |
| `fdi.ftz` | 0 | 0/1 | policy | export processing zone open (build cost held) |
| `fdi.ftz.qadm` | 0.6 | index | policy | zone customs quality (GUESS) |
| `fdi.ftz.ucurb` | 0 | index | policy | zone labour regime (0 = full union rights; 1 = strike ban) |
| `fdi.mil.normal`, `fdi.mil.sd`, `fdi.mil.up`, `fdi.mil.dn`, `fdi.mil.band` | 450, 300, 0.25, 0.025, 0.25 | days per 1,000 / a month / share | calibration | strike reputation (shared with hartals; see hartals_core.md) |
| `own.on`, `own.cap`, `own.payout`, `own.price_mult`, `own.sale` | 1, 1.0, 0.5, 5.0, [] | 0/1, share, share, x, list | policy | ownership layer (sales, cap, profit share) |
| `infra.port.u0` | 0.6 | share | calibration | port utilisation at cutover (GUESS) |
| `hartals.on` | 1 | switch | policy | when on, hartals owns the unrest stocks |

Notes: the facts sheet lists 59 `fdi.*`/`own.*`/`hartals.*` names; `fdi.beta.*` (per-class logit weights bw, bt, be, bz, beq, bfx, binf, bL, bP, bA) and `fdi.rival.<name>` (per-rival anchored tables) are read by name at run time and are not in the facts table. Their values were not read here. Dated changes: none recorded in the facts sheet.

## Calibration and data
- Rival tables (wage, productivity, tax, holiday, zone opening, reer, inflation, strike, POL, aggregation) are from Hydrogen round 12 item 8, interpolated linearly between 1960 and 1985 anchors and held flat after 1985 (held extrapolation).
- Pool: US and Japan manufacturing FDI into developing Asia, USD million a year, anchors at 1960, 1965, 1970, 1975, 1980, 1985 (facts sheet: 25, 55, 115, 240, 490, 560 for the US series; Japan series not read).
- `c` is derived at the cutover from `calib_target` (not a free lever); `const_adj` is the dated scenario lever on top.
- Kerala-side values (`reer0`, `k.prod0`, `k.wage_usd0`, `fdi.pol`, `fdi.exp`, zone and tax settings) are GUESS or Neon 1961 values as marked in the lever notes.

## Tests
`sim/tests/test_core_v3_fdi.py` (12 tests; the facts sheet lists the count, test names not read here). `sim/tests/test_core_v3_r12cores.py` covers the switch-off path (`fdi.endo.on` bit-identical).

## Known faults, held items and policy decisions
- **Engine fault G1 (bug, not a policy):** completed foreign capital (K, `pipe["K"]`) updates only the ownership share omega (in `pre`, through `kval` and profit). `after` does not touch `sec.cap`, so FDI adds no sector capacity. Tracked in `collab/core-v3/V3-1962-PLAN.md` section 4 (G1, to be built after step 3).
- Held: the zone's build cost through works; the holiday's revenue cost (published as `holiday_cost_held`, not posted); the backward-spillover TFP term (diffusion_core); the enclave sourcing share.
- Held: zone opening dates beyond the table; extrapolation after 1985 (held extrapolation; `FDI-RESPONSE.md` Built section).
- Policy decision: `fdi.endo.on` = 1 (on by default per the user's 2026-11-22 rule); `fdi.ftz`, `fdi.fxban`, `fdi.capctrl`, `fdi.const_adj` = 0 by default.
- Policy decision: `fdi.hol.months` = 0 (no holiday, as 1961).
- Lever notes mark many values GUESS; these are not canon. Canon-sensitive choices are flagged for the user.
