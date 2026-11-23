# Portfolio core (`sim/kerala_sim/core_v3/portfolio.py`)

**Switch:** `bank.port.on` (default 1; 0 = the path before it, bit-identical). Sub-switches `bank.port.ss.on` (small savings, 1), `bank.port.gold.on` (gold, 1), `inf.on` (chitty, 1).
**V3-numbers:** V3-233 to V3-238 (see `collab/core-v3/ASSUMPTIONS.md`). **Design source:** `collab/core-v3/BANKING-F1.md` (banking stage F1, 2026-11-23), Neon's central values for every beta.

## Purpose
The households' money portfolio. Households hold notes, gold, chitty subscriptions, bank deposits and small savings. Their shares move toward a softmax target, so that the deposit share responds to the real deposit rate, bank branch density, trust in the banks, the remittance share, and the real chitty and small-savings rates, and gold responds to expected inflation and falling trust. It replaces the fixed notes share of `finance._notes` for households. Firms keep the fixed share.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `h["port"]["s"]` | dict of shares N, G, C, D, P | the household share path (moves at `bank.port.lambda`) |
| `h["port"]["G"]`, `h["port"]["pg"]` | Rs lakh; index | gold memo stock (outside the ledger) and last gold price |
| `h["port"]["pi_e"]` | share a year | expected inflation (EMA, 0.85 / 0.15) |
| `h["port"]["tau"]` | index 0..1 | trust in the banks |
| `h["port"]["off"]` | offices | bank offices (grows at `bank.branch_growth`) |
| `h["port"]["cpi_ring"]` | list of 13 | CPI for the 12-month inflation |
| `h["port"]["V0"]`, `Vprev`, `flows` | Rs lakh | wealth at the cutover; flows by asset |
| `h["C_target"]` | Rs lakh | chitty target (set each month) |
| `cal["port"]` | dict | `active`, switches, alphas, reference levels (`r_dep0`, `r_p0`, `r_ch0`, `pi0`, `rem0`, `B0`, `tau0`), cutover shares |
| `s.sc["hh_money_gap"]` | Rs lakh | constant memo gap: the ledger's household money less the cells' money (HH-3) |

## Model
- **Multinomial-logit (softmax) portfolio target with partial adjustment.** Target shares over the assets are `tgt_a = exp(u_a) / sum_b exp(u_b)` with utilities `u_a` set by the real returns and trust terms; the actual share moves a fraction `lambda` of the gap each month (`bank.port.lambda`, 0.04). Source: BANKING-F1 (collab/core-v3/BANKING-F1.md).
- **Utilities (as in How it works, step 6):** `u_D = alpha_D + beta_rd clip((r_dep - r_dep0) - dpi) + beta_b ln((B + b0)/(B0 + b0)) + beta_tau (tau - tau0) + beta_rem (rem - rem0)`; `u_P = alpha_P + beta_rp clip((ss_rate - r_p0) - dpi)`; `u_C = alpha_C + beta_rc clip((r_chitty - r_ch0) - dpi) - gamma_bc ln(...)`; `u_G = alpha_G + beta_pig dpi - beta_taug (tau - tau0)`; `u_N = 0` (numeraire).
- **Partial adjustment (EMA-type):** `S_a(t+1) = S_a(t) + lambda (tgt_a - S_a(t))`, then renormalised.
- **Expected inflation (ad hoc rule):** `pi_e = 0.85 pi_e + 0.15 pi`, with `pi` the year-on-year CPI change; it enters `dpi = pi_e - pi0`.
- **Calibration:** every alpha is set so the cutover shares are reproduced exactly.

## How it works (each month; yearly steps marked)
1. **Calibration (once, after finance and informal).** Turns the INF chitty liabilities into notes: `K0 = theta_c x chitty` (`theta_c` 0.2). Small savings `P0 = ss0_crore x (1 + ss_sc_uplift) x 100`, capped at 0.9 x household deposits and bank paper; relabelled out of deposits and bank paper into `small_sav` (a government liability). Gold `G0 = gold_flow0 x inc_ann / v_growth0` (flow-neutral, `gold_calib` 1), or `gold0_gdp x GDP` otherwise. Alphas: `alpha_a = ln(s_a / s_N)` at the cutover shares (notes the numeraire, alpha_N = 0). Reproduced to 1e-12 (tested).
2. **pre (after finance.pre).** Interest on small savings: `int_ss = ss_rate/12 x small_sav` posted from government to households.
3. **Trust and failures (`step`).** `tau' = tau + k_ins x DI x (tau_bar - tau) + k_calm x (tau_base - tau) - k_fail x fail_share`, clipped to 0..1. A failure of `fail_share` writes off `fail_share x fail_loss x household deposits` (a valuation change; `nfa0` adjusted), and the insured part `di_coverage` is paid by government (`transfer:di`).
4. **Expected inflation and branches.** `pi = ln(CPI_t / CPI_{t-12})` clipped to -0.3..0.6; `pi_e = 0.85 pi_e + 0.15 pi`. `off *= (1 + branch_growth)^(1/12)`; branch density `B = off / (persons / 1e5)`. Remittance share `rem = remittances / gross income`.
5. **Gold revaluation.** `G = G x pg / pg_prev` (a valuation change of the memo stock).
6. **Targets (`_targets`).** Attractiveness (`dpi = pi_e - pi0`):
   - `u_D = alpha_D + beta_rd x clip((r_dep - r_dep0) - dpi) + beta_b x ln((B + b0)/(B0 + b0)) + beta_tau x (tau - tau0) + beta_rem x (rem - rem0)`
   - `u_P = alpha_P + beta_rp x clip((ss_rate - r_p0) - dpi)`
   - `u_C = alpha_C + beta_rc x clip((r_chitty - r_ch0) - dpi) - gamma_bc x ln(...)`
   - `u_G = alpha_G + beta_pig x dpi - beta_taug x (tau - tau0)`; `u_N = 0`.
   - `clip(x) = clip(x, -0.15, 0.20)` on the real-rate terms.
   - Target shares `tgt = softmax(u)` over active assets. Chitty is frozen when `inf.on` is 0.
   - Ceilings: `tgt_D <= d_ceiling` (excess to the others pro rata); notes floor `tgt_N >= n_floor x liquid money` (taken from deposits).
7. **Share move.** `S_a += lambda x (tgt_a - S_a)` (`bank.port.lambda` 0.04), then renormalised.
8. **Gold.** Target gold `S_G x V - G`. Net purchases are an import: `gold_out = gold_leak x want` (`gold_leak` 1.0); sales are exported only if `gold_export` 1 (otherwise they stay in the kingdom). Capped at 0.5 x household deposits, and (with `ration.gold.on` and `ration.on`) at reserves above the floor (V3-252). Posted as `import:gold` (household to row).
9. **Chitty (`move_chitty`).** Target `h["C_target"] = S_C x V`. Chitty moves by `x = C - target` (positive: chitty falls), limited by the room the funds have (`(inf deposits + inf notes - theta_c x C)/(1 - theta_c)`). The funds' notes are topped up to `theta_c x (C - x)`; the rest is a transfer of INF deposits.
10. **Small savings.** `dP = S_P x V - P` (not below -P), paid household to government (`L.pay`), moved to `small_sav`.
11. **Notes and deposits.** Money `F = N + D` is split `n* = F x S_N/(S_N + S_D)`; `to_currency` moves the difference.
12. **Ledger check.** `s.sc["hh_money_gap"] -= change in household money` so the cells' money (HH-3) is not changed. `m["port"]` reports shares (target and actual), `B`, `pi_e`, gold stock, small savings, deposits to GDP, real deposit rate, and the write-off.

## Inputs
| From | What |
|---|---|
| `finance` | `m["r_dep"]`, `m["cpi"]`, `m["gdp"]`, `m["income_sources"][3]` (remittances), `m["r_L"]` (via cal) |
| `informal` (INF) | `inf.r_chitty`, chitty liabilities (`hh chitty`, `inf` positions) |
| `cells` | `s.cells.gross`, `s.cells.persons` (population, income) |
| `ledger` | all household positions (`hh`, `inf`, `bank`, `gov`) |
| Levers | `bank.port.*`, `bank.trust.*`, `bank.ss_rate`, `bank.gold_price`, `bank.gold_leak`, `bank.gold_export`, `bank.fail_*`, `bank.di_coverage`, `bank.branch_growth`, `inf.on`, `inf.r_chitty`, `ration.gold.on`, `ration.on` |

## Outputs
| To | What |
|---|---|
| ledger | `posts` `import:gold` (hh to row), `interest:small_sav` (gov to hh), `transfer:di` (gov to hh); the notes, deposits, chitty and small-savings moves |
| `finance` | `m["port_gold_out"]`, `s.hist["port_gold_out_prev"]` (for the reserve-floor backstop); `finance._notes` is skipped for households |
| report | `m["port"]` (shares, targets, actual, V, B, pi_e, gold stock, small savings, `dep_gdp`, `real_dep_rate`, `writeoff`), `m["ss_collected"]`, `m["int_ss"]` |
| cells | not written (HH-3: the cells' money is unchanged; the gap is in `hh_money_gap`) |

## Levers
Defaults from `sim/policy/params/core_v3.yaml`.

| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `bank.port.on` | 1 | switch | policy | households' portfolio on (0 = old notes share) |
| `bank.port.ss.on`, `bank.port.gold.on` | 1, 1 | switch | policy | small savings and gold in the portfolio |
| `bank.port.gold_calib` | 1 | switch | calibration | gold stock set by flow neutrality (else `gold0_gdp`) |
| `bank.port.theta_c` | 0.2 | share | calibration | notes held by chitty funds |
| `bank.port.ss0_crore` | 16.5 | Rs crore | calibration | Kerala POSB and small savings, 1960 (Hydrogen 1G, estimate) |
| `bank.port.ss_sc_uplift` | 0.12 | share | calibration | ESTIMATE: South Canara added by population |
| `bank.port.gold0_gdp` | 0.15 | share of GDP | calibration | GUESS; used only when `gold_calib` 0 |
| `bank.gold_flow0` | 0.003 | share of household income | calibration | GUESS: net gold purchases at the cutover |
| `bank.port.v_growth0` | 0.08 | rate a year | calibration | ESTIMATE of household wealth growth |
| `bank.port.b0` | 1.0 | offices per 100,000 | calibration | offset in the branch term |
| `bank.port.beta_rd` | 6.0 | x | calibration | deposit share response to the real deposit rate |
| `bank.port.beta_b` | 0.65 | x | calibration | deposit share response to branch density (Neon 0.45-0.85) |
| `bank.port.beta_tau` | 1.1 | x | calibration | deposit share response to trust (Neon 0.8-1.5) |
| `bank.port.beta_rem` | 2.0 | x | calibration | deposit share response to remittances (Neon 1.5-3) |
| `bank.port.beta_rp`, `bank.port.beta_rc` | 4.0, 3.0 | x | calibration | small-savings and chitty responses to real rates |
| `bank.port.beta_pig`, `bank.port.beta_taug`, `bank.port.gamma_bc` | 3.0, 0.8, 0.4 | x | calibration | gold responses to inflation and trust; chitty loss with branches |
| `bank.port.d_ceiling` | 0.7 | share | calibration | cap on the deposit share |
| `bank.port.n_floor` | 0.15 | share | calibration | notes floor on liquid money |
| `bank.port.lambda` | 0.04 | per month | calibration | speed of the share path (Neon 0.02-0.06) |
| `bank.port.offices0` | 305 | offices | calibration | bank offices at the cutover (Kerala 242 Hydrogen 1A, South Canara about 63) |
| `bank.branch_growth` | 0.118 | rate a year | policy | growth of bank offices (real path to 1969) |
| `bank.trust.tau0`, `bank.trust.tau_base`, `bank.trust.tau_bar` | 0.5, 0.6, 0.9 | index | calibration | trust at the cutover; recovery targets without and with insurance |
| `bank.trust.k_calm`, `bank.trust.k_ins`, `bank.trust.k_fail` | 0.005, 0.03, 4.0 | per month; x | calibration | trust speeds and loss per failed share |
| `bank.fail_share`, `bank.fail_loss`, `bank.di_coverage` | 0, 0.5, 0 | share | policy / calibration | bank failure shock; loss on failed deposits; insured share (none) |
| `bank.gold_leak`, `bank.gold_export` | 1.0, 0 | share, switch | policy | gold purchases imported; sales exported or not |
| `bank.gold_price` | 1.0 | index | policy | gold price in rupees (flat) |
| `bank.ss_rate` | 0.04 | rate a year | policy | interest on small savings (cutover rate) |
| `inf.on`, `inf.r_chitty` | 1, 0.05 | switch, rate | policy / calibration | informal sector on; chitty return (estimate) |

## Calibration and data
- Household notes, deposits and chitty come from the ledger at the cutover (`hh currency`, `hh deposits`, `hh chitty`); small savings and gold are set here (see step 1). The cutover shares are read back as `c["shares0"]`.
- `ss0_crore` 16.5 is an estimate from Hydrogen 1G; `offices0` 305 is Hydrogen 1A plus South Canara interpolated; `ss_sc_uplift` 0.12 is an ESTIMATE; `gold_flow0` 0.003 and `gold0_gdp` 0.15 are GUESS (Indian household gold 10-20 percent of GDP).
- Trust parameters and the beta values are the BANKING-F1 design values (Neon central). `v_growth0` 0.08 is measured on the old path (estimate).
- Estimates and guesses listed above are logged in `ASSUMPTIONS.md` V3-233.

## Tests
- `sim/tests/test_core_v3_portfolio.py`: 12 tests (the seven checks of BANKING-F1 section 7, plus the cutover relabelling, gold and small-savings checks, per the design note). Full content not read here.

## Known faults, held items and policy decisions
- **Policy decision (held):** `bank.fail_share` and `bank.di_coverage` are 0 by default: the kingdom has no deposit insurance (India's DIC of 1962 is not applied). Canon question for the user.
- **Policy decision (held):** `bank.gold_export` 0 (gold sales stay in the kingdom) and `bank.gold_leak` 1.0 (purchases are imports); canon-relevant.
- **Engine fault, fixed (V3-252):** the gold import was posted after the reserve-floor backstop, which breached the floor in 1970-09. The portfolio now caps gold at reserves above the floor (under `ration.gold.on`).
- **Held (BANKING-F1 section 5):** `inf.reach_growth` is kept working when `bank.port.on` is 0; step 5 of informal skips subscriptions when the portfolio is on.
- **Bug, none found** in this file on reading.
