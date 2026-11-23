# households_core (`sim/kerala_sim/core_v3/households.py`)

**Switch:** `rer.on` (real-exchange-rate channels), `invest.kal_on` (Kaleckian investment, else accelerator), `hh.mobility.on` (January class mobility); `fix.hh_ye.on`, `fix.fin_cap.on` are fixes with 0 = old path.
**V3 numbers:** V3-16 (consumption offset), V3-17 (source prior), V3-24, V3-26, V3-28, V3-32, V3-38 (informal absorption), V3-47 (labour force, u 8.8 percent), V3-48 (ration requirement), V3-50 (rice open price), V3-51 (Stone-Geary subsistence), V3-55 (Plan gate), V3-56 (real exchange rate, remittance spending), V3-91 (investment and utilisation), V3-96 (Kaleckian investment), V3-227, V3-228 (finance cap fixes), V3-247 (class mobility), V3-255 (hartal hurdle premium). **Design source:** module docstring (Gemini part 1 buffer-stock consumption; Neon round 10 section 3 for V3-96); legacy `households.yaml` transitions for V3-247.

## Purpose
Owns the 450 cells (division x settlement x community x class): their income by source, tax, expected income, consumption, saving, deposits, household investment, poverty, and unemployment. It is the demand side of the goods market and the source of the labour force and class shares that the mobility rules change each January.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `cells.gross`, `cells.tax`, `cells.income` | (D,U,C,K) lakh Rs a month | gross income, tax, net income by cell |
| `cells.cons`, `cells.deposits` | (D,U,C,K) lakh Rs | consumption; deposits (wealth V) |
| `cells.labour_force`, `cells.employed`, `cells.unemployed` | persons | labour force, employment, unemployment by cell |
| `cells.cs`, `cells.persons` | class shares; persons | class mix within each division/settlement/community (mobility changes it) |
| `h["Ye"]` | (D,U,C,K) lakh Rs | expected income (buffer-stock state) |
| `h["V_prev"]`, `h["dep0"]` | lakh Rs | last month's wealth; cutover deposits |
| `h["inc_ring"]`, `h["q_ring"]` | 12-month rings | cell income by calendar month (seasonal index); real output by month |
| `h["mob_emp"]`, `h["mob_grad"]`, `h["mob_unmet"]`, `h["mob_last"]` | lists / arrays | mobility bookkeeping (worker and white-collar employment, graduates, months below floor) |
| `h["kal"]`-related `cal["kal"]` | dict | Kaleckian baselines (pi0, r0, share0, sur0) and history of multiples |

## Model
- **Buffer-stock consumption (Gemini part 1, original equations).** Expected income `Ye` is an EMA of disposable income, with weight `hh.theta_y`; consumption `C_raw = F + a1 max(0, Ye - F) + a2 (V - lam 12 Ye) + (1 - s_rem) R + o Ye`, with the floor `F` and wealth target `lam` (`hh.lambda`), and a calibrated offset `o` (V3-16).
- **Subsistence floor and Stone-Geary (V3-51).** Floor `F = sum(gam) zeta0 sp floor_rel P / 1e5`; staple quantities (`hh.sub_share`, rice) are bought first at any price, the rest by marginal budget shares `bmat`.
- **Cell-level income by source (ad hoc, raked to World totals; V3-17).** Shares from `hh.source_prior` raked to class income and source totals.
- **Kaleckian private investment (Neon round 10 section 3; V3-96).** `I/I0 = 1 + eps_pi (pi/pi0 - 1) + eps_u (u_dl - 1) - eps_r (r_real - r0) + eps_g (g_e - g0) + phi_inf (K - 1)`, clipped to [`invest.lo`, `invest.hi`]; rise limited to `invest.ramp_pts` points of output a year; capped by finance (retained profit above cutover x `invest.ret_share`, a share `invest.credit_share` of bank credit room, and FDI).
- **Unemployment by labour demand with class chance (ad hoc).** `E_total = sum(L_s) + emp_other + absorb (LF - labour force mark)`, `absorb = clip(labour.informal_absorb + labour.absorb_growth g12, 0, 1)` (V3-38); cells take `LF emp_prop` in proportion, capped at `LF`.
- **Lognormal poverty (ad hoc, one calibration scalar).** `P(poor) = Phi((ln z - mu)/sigma)`, `mu = ln C_pc - sigma^2/2`, `z = pov_zeta zeta0 sum(gam) sp floor_rel`; `pov_zeta` is bisected to the World's 40.9 percent at cutover.
- **Real-exchange-rate spending mix (V3-56).** Non-tradable share `beta_nt_dom` (0.45), raised with remittance share toward `beta_nt_rem` (0.68).
- **Yearly class mobility (ad hoc transition rules, V3-247).** Labourer <-> worker moves with worker-sector job growth (cap `hh.mobility.lab_cap`); any class to middle with white-collar job growth (cap `middle_cap`); owners sell up after `distress_months` with `distress_rate`; graduates enter the middle; kernel-displaced workers fall to labourer (`displaced_share`, `displaced_cap`).

## How it works (each month; yearly steps marked)
1. **January mobility (yearly, `january`, if `hh.mobility.on` and month 1).** Uses the year's worker and white-collar employment growth; see Model. The first January after cutover moves nobody.
2. **Employment.** `g12` = 12-month real output growth; `absorb` as Model; `E_total` and cell shares as Model; `U_cell = LF - E`; `m["u_now"] = sum(U)/sum(LF)`.
3. **Income by source.** `wb_priv = sum(wb) + fa_wage0 x wi`; `draw = rho_pi x surplus_hh + bank_div + excess_payout`; `remit = Rtot0 x E x (1 + remit.growth)^(n/12)`; `tot = [wb_priv, W_pub, draw, remit, transfers, interest]`. Cell shares `sh` are adjusted for employment (`E / emp0_cell`) and deposits (`dep / dep0`).
4. **Tax and disposable income.** `tax = gross x tau x tax.pit_scale x tax_mult`; `Ynet = gross - tax`; `Yd = Ynet - R` (remittances excluded).
5. **Expected income (buffer-stock).** `Ye = (1 - th) Ye_prev (1 + pi_e) + th (Yd [- R if fix.hh_ye.on is 0]) / S_idx`, `pi_e` the trailing 12-month CPI growth / 12, `S_idx` the seasonal index from the cell's 12-month ring, clipped [0.5, 2].
6. **Prices seen by cells.** Rice price in the cell: `q x pr_rel + (1 - q) x open_rel`; floor relative `floor_rel` and `F` as Model.
7. **Consumption.** `raw = (F + a1 max(0, Ye - F) + a2 (V - lam 12 Ye) + (1 - s_rem) R + offset Ye) x seasf`, `seasf = 1 + hh.cons_seasonality (S_idx - 1)`; `cap = Yd + R + draw_psi V`; `C = clip(raw, min(F, cap), max(cap, min(F, cap)))`.
8. **Saving and investment.** `sav = Yd + R - C`; `inv = min(iota Ye, 0.5 max(V + sav, 0))` (V3-26); with `invest.kal_on` the Kaleckian multiple applies, else `clip(1 + growth.inv_beta (u_dl - 1), 0.7, 1.5)` (V3-91).
9. **Wealth.** `V_t = V + sav - inv`.
10. **Goods spending.** Budget shares `_shares` (Stone-Geary, `bmat_eff` when `rer.on`); `ration = min(ration_q x pop share x P_r x ration_frac, 0.98 rice)`; unmet ration requirement is bought in the open market at `rice.open_premium` over the ration price, paid from other goods (`ration.spill`, capped at half of other goods).
11. **Poverty and standard of living.** Lognormal CDF as Model; `m["poverty"]` is persons-weighted.
12. **Mobility bookkeeping (month-end, if on).** `record_mobility`: employment of worker and white-collar sectors, graduates, and months where cash is below floor by more than 1 percent (`mob_unmet`).

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| `production_core` | `m["q"]`, `m["L_s"]`, `m["wb"]`, `m["surplus"]`, `s.sec.employment`, `m["gdp"]` |
| `fiscal` | `m["W_pub"]`, `m["transfers"]`, `m["int_hh"]`, `m["int_ss"]`, `m["tax_mult"]`, `m["education"]` |
| `market_trade` | `m["Peff"]`, `m["Pg"]`, `m["pr_rel"]`, `m["p"]`, `m["P_r"]`, `m["cpi"]`, `h["cpi_hist"]`, `h["u_dl"]`, `h["wi"]` |
| `finance` | `m["bank_div"]`, `m["excess_payout"]`, `m["r_L"]`, `m["fdi_in"]`, `m["ration_unmet"]`, `h["credit_room"]` |
| `prod_core` | `h["prod_disp"]` (V3-247) |
| `hartals_core` | `h["hartals"]["rho_bar"]` (V3-255) |
| `gate` | `cal["gate"]["K"]` (Plan completions) |
| Levers | `hh.*`, `invest.*`, `rer.*`, `labour.*`, `ration.*`, `rice.open_premium`, `remit.growth`, `tax.pit_scale`, `floor.subsistence_rs_head0`; see facts sheet |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| `market_trade` | `m["cons_goods"]` (six goods, nominal), `m["I_hh"]`, `m["C_total"]`, `m["hh_direct_import"]`, `m["ration_sales"]`, `m["ration_spill"]` |
| `production_core` / labour | `m["u_now"]`, `m["unemp_rate"]`, `m["absorb"]`, `m["income_sources"]` |
| `fiscal` | `m["tax_hh"]`, `m["hh_money_cells"]` |
| `state` | `cells.cons`, `cells.deposits`, `cells.gross`, `cells.income`, `cells.employed`, `cells.unemployed`, `cells.cs`, `cells.persons`, `h["Ye"]`, `h["V_prev"]`, `m["kal"]` |
| record | `m["poverty"]`, `m["pov_cell"]`, `m["P_floor"]`, `h["mob_last"]` |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `hh.alpha1` | [0.86, 0.94, 0.97, 0.93, 0.84, 0.76] | share | calibration | marginal propensity to consume above floor, by class |
| `hh.alpha2` | [0.04, 0.08, 0.08, 0.06, 0.04, 0.03] | a month | calibration | wealth correction speed |
| `hh.lambda` | [0.35, 0.15, 0.10, 0.22, 0.45, 0.65] | years of income | calibration | target wealth over annual income |
| `hh.theta_y` | 0.25 | weight | calibration | weight of this month's income in expected income |
| `hh.draw_psi` | 0.5 | share of wealth | calibration | largest share of wealth drawn a month (V3-24) |
| `hh.remit_save` | 0.25 | share | calibration | share of remittances saved |
| `hh.cons_seasonality` | 1.0 | share | calibration | share of income seasonality consumption follows |
| `hh.sub_share` | [0.5, 0, 0, 0, 0, 0] | share | calibration | Stone-Geary subsistence share (V3-51) |
| `floor.subsistence_rs_head0` | 9.27097 | Rs a head a month | calibration | cutover subsistence cost |
| `labour.informal_absorb` | 0.3 | share | calibration | share of labour-force growth absorbed outside the 13 sectors (V3-30, V3-38) |
| `labour.absorb_growth` | 0.0 | x | calibration | informal absorption rises with 12-month output growth (V3-38) |
| `labour.u_1961` | 0.088 | rate | calibration | cutover unemployment (V3-47) |
| `invest.kal_on` | 1 | 0/1 | policy | Kaleckian investment (V3-96) |
| `invest.eps_pi`, `invest.eps_u`, `invest.eps_r`, `invest.eps_g` | 0.8, 1.0, 3.0, 4.0 | x | calibration | Kaleckian elasticities (eps_g and eps_r, eps_pi GUESS) |
| `invest.phi_inf` | 0.25 | x | calibration | crowding-in by finished Plan projects |
| `invest.g0` | 0.03 | a year | calibration | expected growth at cutover (GUESS) |
| `invest.lo`, `invest.hi` | 0.6, 2.0 | x | calibration | multiple bounds |
| `invest.ramp_pts` | 1.5 | points of output | calibration | most investment may rise in a year |
| `invest.fin_on` | 1 | 0/1 | policy | finance cap on the extra investment (V3-96) |
| `invest.ret_share`, `invest.credit_share` | 0.6, 0.1 | share | calibration | retained profit and credit room shares (GUESS) |
| `growth.inv_beta` | 1.0 | x | calibration | accelerator response when `invest.kal_on` is 0 (V3-91) |
| `rer.on` | 1 | switch | policy | real-exchange-rate channels (V3-56) |
| `rer.beta_nt_dom`, `rer.beta_nt_rem` | 0.45, 0.68 | share | calibration | non-tradable spending shares (Neon) |
| `ration.class_tilt` | [0.3, 1.0, 1.2, 1.1, 0.5, 0.15] | x | calibration | ration share by class |
| `ration.price` | 21.3475 | Rs a maund | policy | dated path in the facts sheet (V3-46) |
| `ration.spill` | 1.0 | share | calibration | open-market premium paid from other goods (V3-48) |
| `rice.open_premium` | 0.176 | share | calibration | open over ration price (V3-50) |
| `remit.growth` | 0.0 | a year | policy | remittance growth in foreign currency |
| `tax.pit_scale` | 1.0 | x | policy | direct tax scale |
| `hh.mobility.on` | 1 | switch | policy | yearly class mobility (V3-247) |
| `hh.mobility.lab_cap`, `middle_cap`, `distress_rate` | 0.05, 0.05, 0.04 | share a year | calibration | mobility caps and distress sales (legacy values) |
| `hh.mobility.distress_months` | 3 | months | calibration | months below floor that start distress |
| `hh.mobility.displaced_share`, `displaced_cap` | 0.6, 0.5 | share | calibration | kernel-displaced workers falling to labourer |
| `hh.mobility.persons_per_graduate` | 1.0 | persons | calibration | graduates into middle class (GUESS, A-ED-21) |
| `hh.mobility.replace_hh9` | 0 | switch | policy | graduate channel replaces white-collar rule |

The other `hh.mobility.*` vectors (`worker_sectors`, `white_sectors`, `middle_from`, `distress_to`) are in the facts sheet.

## Calibration and data
- Cutover (1961-12) from `marks["flows_1961"]`: sources by class (raked from `hh.source_prior`, V3-17); `tau` from tax; `lf_rate` scaled to 8.8 percent unemployment (V3-47, NSS 16th round via Hydrogen).
- `alpha`, `lambda`, `offset` set so the cutover month reproduces the World's consumption (V3-16); `iota` = cutover household investment over expected income.
- Stone-Geary quantities `qsub_pp` from `sub_share` (V3-51); `chi` scales budget shares to the World's six-good totals.
- Poverty: `sigma_class`, `beta_class`, `poverty_pct` 40.907 from the World; `pov_zeta` bisected.
- Mobility worker and white-collar sector lists from the legacy `households.yaml` (V3-247).
- GUESS or estimate: `invest.eps_pi`, `eps_g`, `eps_r`, `g0`, `ret_share`, `credit_share`, `persons_per_graduate`.

## Tests
- `sim/tests/test_households.py` exists (listed in the test directory). What it checks was not read in this pass.
- No other test file was found that imports `households` in the grep; not further searched.

## Known faults, held items and policy decisions
- **Engine fault (investment, G2 held):** household and small-enterprise investment is capped by a finance rule (V3-96), but bank credit is working capital only, so credit-funded investment does not reach capacity. Source: V3-1962-PLAN.md section 4 (G2).
- **Engine fault (labour absorption, G6):** `labour.informal_absorb` 0.3 is part of why unemployment falls too far. Source: V3-1962-PLAN.md section 4 (G6), V3-38.
- **Bug (fixed, kept as switch):** expected income subtracted remittances twice; `fix.hh_ye.on` 1 is the fix (V3-227). Likewise `fix.fin_cap.on` (V3-228). Old paths kept at 0.
- **Estimate (held):** Kaleckian elasticities `eps_pi`, `eps_g`, `eps_r`, `g0`, `ret_share`, `credit_share` are GUESS values (V3-96).
- **Policy decision:** `invest.kal_on` and `invest.fin_on` (V3-96); mobility caps and graduate rule `persons_per_graduate` (V3-247, GUESS).
- **Policy decision:** `ration.price` dated path (V3-46) and `rice.open_premium` 0.176 (V3-50).
- Not checked in this pass: V3-17, V3-24, V3-26, V3-30, V3-46 full text beyond the facts sheet lines.
