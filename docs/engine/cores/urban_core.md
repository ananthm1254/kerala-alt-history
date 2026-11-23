# urban_core (`sim/kerala_sim/core_v3/urban_core.py`, `urban_ext.py`, `urban_data.py`)

**Switch:** `urban.on` (default 1; 0 = nothing computed, bit-identical), `urban.core` (1 = full engine; 0 = the old V3-204 reporter, which publishes only). Plugins: `urban.land.on` (U2, LandHousing), `urban.muni.on` (U3, Muni), `urban.census.on` (U4, Census), `urban.graph.on` (road and rail shortest paths), `urban.writeback.on` (V3-248, moves the rural-to-town flows into the cohort array).
**V3 numbers:** V3-204 (reporter), V3-207 to V3-226 (the full urban engine), V3-248 (overlay written into the cohort array). **Design source:** `collab/core-v3/URBAN.md`; Neon round 4 (sections 2, 4, 7). Harris-Todaro-style logit migration per the Neon design.

## Purpose
Models the urban population of Kerala by taluk (80 slots): how many people live in towns, where firms locate, how agglomeration changes sector productivity, how rural people move to towns, and how land, housing and municipal finance respond. Its one channel back into the economy is the statewide sector productivity multiplier `h["urban_tfp"]` (read by production and market trade); the taluk populations are written back to the cohort array by the writeback overlay (V3-248). The stabilisers (primacy, public housing, FAR, municipal stress) raise halt-card flags and apply nothing.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `Nu` (`self.Nu`) | (80,) persons | urban people by taluk slot (grows with cohort totals; moved by migration and the in-situ shift) |
| `n_prev`, `c0`, `Nu0`, `u0` | (80,) | last month's cohort total; cutover totals; cutover urban people |
| `mig`, `mig_applied`, `pend` | (80,), (80,), (80,80) | cumulative net migration overlay; part already written back; flows not yet written back |
| `Mst` | (80,80) persons | migrant stock from slot j in the urban part of slot i (for the network term) |
| `w` (w0), `w[s,i]` | (13,80) | employment shares by sector and slot (rows sum to 1); evolves with the location logit |
| `Zu0`, `Zu` | km2 | urban land by slot (`Zu0` from density; replaced by the land engine's `Zu` when on) |
| `tau`, `expd` | (80,80) hours; (80,80) | travel times; `exp(-e_lambda tau)` |
| `pole_infra`, `pole_months` | (80,) lakh | cumulative pole infrastructure by slot (depreciated at `pole.dep`) |
| `tfp_prev`, `tfp_next` | (13,) | sector multiplier at the last and next annual step (linear within the year) |
| `ref` | dict | cutover reference: U, E, density, Nu, MA, Abar, cap (every effect is measured against it) |
| `h["urban_tfp"]` | (13,) | the live multiplier |
| `h["urban_paddy_rel"]` | scalar | paddy stock against the real path (LandHousing; used by crop_core) |
| `flags`, `diag` | dict | halt-card flags; agglomeration diagnostics (components, Zipf, primacy) |
| `self.st` | dict | the state at the last annual step (E, dens, MA, C, A, Abar, lnA, cap, x) |
| Plugins (`LandHousing`, `Muni`, `Census`) | objects | U2 housing and land stocks; U3 municipal debt and rationing; U4 census towns and events |

## Model
- **Gravity market access (ad hoc gravity with distance decay).** `MA_i = sum_j Y_j tau_ij^(-theta_ma) + phi_port sum_p pw_p tau_ip^(-theta_ma)`, where `Y_j` is the population share and the port term enters at the coastal slots.
- **Effective size (distance-decay accessibility, Neon).** `E_i = sum_j exp(-e_lambda tau_ij) U_j`, with `U_j` the non-farm employment in slot j.
- **Agglomeration productivity (Neon section 2 power form).** `ln A_si = eps_s ln(E_i/Ebar) + eta_s ln(D_i/Dbar) + gamma_s ln(q_wat MAr pole_f) - cong_s ln C_i`, where `D_i` is urban density `Nu/Zu`, `q_wat` the infrastructure water quality, `MAr` market access against cutover, and `pole_f = 1 + omega_pole pinf/100`.
- **Congestion (power kink).** `C_i = 1 + kappa1 x_i^kappa2`, `x_i = (Nu_i/sum Nu0)/cap_i/cong_x0`, `cap_i = cap_sh (1 + (road_rel - 1) rho) + pinf cap_per_lakh`.
- **Sector TFP from the employment-weighted mean (ad hoc aggregation).** `Abar_s = sum_i L_si A_si / sum_i L_si`; `m_s = clip(1 + tfp_pass (Abar_s / Abar_s,ref - 1), tfp_min, tfp_max)`. No separate production functions (see Model note).
- **Travel time on the road-rail graph (distance over speed, shortest paths).** `tau_ij = circuity d_ij / (v_inter road_rel)`, with `road_rel = (surf/surf0)^road_elast`; intra-taluk `tau_ii = d_own/v_intra`; with `graph.on`, Dijkstra over kNN (`graph.k`) road edges and open rail lines (`v_rail = v_rail (rail/rail0)^rail_elast corridor_speed`, `rail_circuity`, `rail_dwell`).
- **Logit location of firms (conditional logit, Neon).** Sector s places new investment at taluk i with share `sh_si = w0_si exp(beta_s (Pi_si - max Pi))`, `Pi_si = lnA_si - alpha_w ln wage_i - alpha_z ln pz_i + alpha_pole act_i`; the share moves the employment weights by `r_s = loc_rate_s scale`, `scale = clip(I/I_ref, 0.5, 2)`.
- **Harris-Todaro rural-to-town migration (logit destination choice with an expected-wage term).** Expected urban income `yexp_i = pform w_formal wage_i + (1 - pform) winf_i`, `winf_i = w_inf crowd_i^(-crowd_elast) wage_i^0.5`, `pform = min(1, rho kp)`, `rho = formal jobs / (Nu lf_part)`. Destination utility `V_ij = ln yexp_i - omega_h ln rent_i - phi_am ln C_i + phi_net ln(1 + Mst_ij/N_i) - phi_dist tau_ij`. Choice probability `p_ij = exp(sig (V_ij - Vstay)) / (1 + sum_k exp(sig (V_ik - Vstay)))`, `Vstay = ln y_rural + stay_cost`.
- **Mover pool and out-cap (ad hoc).** Flow `F_ij = mu Nr_j p_ij`, scaled down so out-migration is at most `out_cap` of the taluk's people.
- **In-situ urban share (logit shift, Neon).** `u2 = logistic(logit(u) + d)`, `d = beta_insitu ln(nf/nf0)` (change since the last month); the reporter uses `beta` on the same logic.
- **Agglomeration and Zipf diagnostics (ad hoc).** Taluks with urban share at or above `agg_share` joined when peak travel time is at most `tau_comm` (union-find); a component with at least `agg_min` urban people is an agglomeration; `zeta = -slope` of ln(rank - 0.5) on ln(population).
- **Density-based land price (ad hoc power).** `pz_i = (D_i/D_ref)^zeta_z yinc^land_income_elast` (land price relative to cutover; replaced by the land engine when on).

### Plugin models
- **Land conversion (LandHousing, U2; Neon section 4).** `want = chi_z Zu max(prem - 1, 0)^nu_z`, `prem = pz_abs/(pagri m_bar)`, `pz_abs = (D/D_ref)^zeta_z yinc^land_income_elast`, `yinc` = real income per head against cutover. Conversion is from paddy and dry land (paddy net of `lambda_pad`), capped at `0.7 area - Zu`.
- **Paddy against the real path.** `urban_paddy_rel = clip(sum Zpad / sum Zpad_ref, 0.5, 1.2)`; `Zpad_ref` uses the real protection `lambda_pad_ref`. Feeds the rice response (`crop_core`, V3-218).
- **Housing (stock-flow, rent and price response).** `D = Nu/hh_size`; slum share `s = clip(slum0 (ph_y/ph_y0)^slum_elast, 0, 0.7)`; formal stock `Hf_t = Hf (1 - delta_h) + starts`; rent `rent *= (Df/Hf)^xi_r`; house price `ph = theta_h rent + (1 - theta_h)(cost_share c_rel + (1 - cost_share) pz far_ref/far)`; starts `= max(Df(1 + gD) - Hf(1 - delta_h) + phi_h resp Hf, 0)`, `resp = max(ph/c_rel - 1, -0.5)`. Mortgage flow `ltv val starts` (published, not posted).
- **Municipal finance (Muni, U3).** Need `N_need = Nu0 (Nu/Nu0)(1 + 0.5 (C - 1))`; revenue `rev = rev0 tax_base (1 + muni_transfer)`, `rev0 = muni_cover0 need/tax_base` at cutover; due `= need + muni_interest B`; borrowing `min(gap, b_bar rev - B)`; repayment `min(B, 0.5 max(rev - due, 0))`; road-share reach `rho = clip((rev + borrow)/due, 0, 1)`.
- **Census towns (Census, U4).** Taluk male non-farm share mean `m_i = nonfarm_male_i + ct_lift (nf - nf0) + ct_urb_lift (urban share - cutover share)`; past-test share `P(X > ct_nonag_thresh)` for `X ~ Beta(m kappa, (1 - m) kappa)` (`ct_conc`); census-town population `ct_pop = Nr past dens_ok ct_size_share`; count `= extra/ct_mean_size`, `extra` beyond the base date `ct_base_date`.

## How it works (each month; yearly steps marked)
1. **Switches.** If `urban.on` is 0, return. If `urban.core` is 0, run the old reporter (`_reporter`) and return. Set active plugins (`ext`).
2. **Write-back (V3-248).** Last month's pending moves go into the cohort array (`writeback`), zero-sum, weighted by `urban.wb.age_w` and `wb.sex_w` and capped at `wb.max_share` of a slot's rural people.
3. **Growth and in-situ shift.** `Nu *= n_c / n_prev` (cohort growth); `d = beta_insitu ln(nf/nf0) - previous`; `Nu` moves by the logit shift `u2`.
4. **Accumulate the year.** Sum `L_s`, `I_real`, `out` for the annual step; monthly plugin hook.
5. **TFP path.** `h["urban_tfp"] = tfp_prev + (tfp_next - tfp_prev)(mo/12)` (linear within the year; at December the annual value).
6. **Publish.** `m["urban"]` (`pop`, `share`, `taluk_pop`, `division_pop`, `nonfarm_share`, `agglo`, `zeta`, `primacy`, `flags`, `tfp`, `bound`) and plugin outputs (`land_housing`, `muni`, `census`).
7. **Annual step (December, `annual`).**
   a. Poles: each package's monthly money `urban.pole.lakh_pa`; `pole_infra += money pole.infra_share`; `pole_infra *= (1 - pole.dep)`; spending split by `pole.split`, designated share capped at `pole.max_share`.
   b. Firm location: `wage_i = (E_i/Ebar)^omega_w`; `pz` as Model; `Pi`, `sh`, `r_s`, `w_s` update (Model).
   c. Migration (`_migrate`, Model); Nu and the overlay update (`mig += in - out`).
   d. Re-evaluate the state (`st2`); diagnostics (`_diagnose`); plugin annual steps (LandHousing, Muni, Census).
   e. TFP target `newm_s = clip(1 + tfp_pass (Abar_s/Abar_ref - 1), tfp_min, tfp_max)`, `newm = 1` where no labour.
   f. Reset the accumulator.
8. **Travel times.** Recomputed each December (`_speed`) with the road and rail stocks.

Calibration (`calibrate`): `u0_i` = 1961 urban share; `kappa` scales the reporter to `share_1961`; urban stock `Nu` from the towns file (`u_file pop_file`) scaled to the 1961 census share, capped at 97 percent of taluk population; `Zu0 = min(Nu/dens0, 0.7 area)`; `_check_bounds` asserts `max(eps + eta) < alpha_z zeta_z + alpha_w omega_w` (no black hole).

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| demography | `state.pop.n` (cohort totals by slot); `demography.core.N` (for writeback) |
| production / market | `m["q"]` (non-farm share), `m["L_s"]`, `m["out"]`, `m["I_real"]`, `m["cpi"]` |
| infrastructure core | `infra.surf` (road stock), `infra.rail`, `infra.wat`, `infra.cond[WATER]` (water quality) |
| geography (`urban_data`) | `UrbanGeo`: centroid distances, areas, zones, coast, active slots, port slots, rail lines (from `sim/data/manual/urban_taluk.csv`) |
| settlement registry (Census) | `collab/core-v3/gemini/hydrogen-r5/settlement_registry.csv` (for proposed place names only) |
| crop core | `h["urban_paddy_rel"]` is an output of this core, read by crop_core |
| Levers | `urban.*` (see Levers) |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| production_core, market_trade | `h["urban_tfp"]` (13,) sector multiplier |
| crop_core | `h["urban_paddy_rel"]` (V3-218) |
| demography | writeback `add_array` (V3-248; zero-sum; `m["urban_wb"]["moved"]`) |
| sim.m | `m["urban"]` (dict, see step 6); plugin outputs `land_housing`, `muni`, `census` |
| halt card | `m["urban"]["flags"]`: `primacy`, `public_housing`, `far_relaxation`, `municipal_stress` (applied: False) |

No ledger postings: the mortgage and informal-loan flows are published only (held, see below).

## Levers
The engine has 117 unique levers (76 in `urban_core`, 44 in `urban_ext`, with `urban.omega_w`, `urban.zeta_z` and `urban.share_1961` shared). Grouped by sub-prefix; the full named list with values, tiers and dated changes is in `docs/engine/cores/_facts/urban_core.md` and `_facts/urban_ext.md`.

| Group (sub-prefix) | Levers | Default (examples) | Tier | Note (short) |
|---|---|---|---|---|
| Switches | `urban.on`, `urban.core`, `urban.land.on`, `urban.muni.on`, `urban.census.on`, `urban.graph.on`, `urban.writeback.on` | 1 each | calibration / policy | on/off of the engine and each plugin; 0 = old path |
| Cutover and geography | `urban.share_1961` (0.1535), `urban.a_urb`, `urban.agri_sectors` [0,1,2,4], `urban.inland_fish` (0.15) | | calibration | 1961 urban share; sector urban employment weights; farm sector list; inland fishing weight |
| Travel and road graph | `urban.circuity` (1.3), `urban.v_inter` (25 km/h), `urban.v_intra` (15), `urban.own_area_share` (0.05), `urban.road_elast` (0.3), `urban.graph.k` (4) | | calibration | road distance and speed; GUESS and ESTIMATE |
| Rail | `urban.rail.lines_open` [0..7], `urban.rail_circuity` (1.15), `urban.v_rail` (40), `urban.rail_dwell` (0.1), `urban.rail_elast` (0.3), `urban.corridor_speed` (1.0) | | calibration / policy | open rail lines (Hydrogen round 5); corridor speed is a user lever |
| Decay and access | `urban.e_lambda` (2.0), `urban.theta_ma` (1.2), `urban.phi_port` (0.1) | | calibration | distance decay; market-access exponent; port weight |
| Productivity | `urban.eps` (by sector), `urban.eta` (by sector), `urban.gamma` (by sector), `urban.cong_sector`, `urban.cong_x0` (3.0), `urban.kappa1` (0.08), `urban.kappa2` (1.75), `urban.cap_per_lakh` (3.3e-5), `urban.tfp_min` (0.9), `urban.tfp_max` (1.1), `urban.tfp_pass` (1.0) | eps, eta, gamma as Neon section 2 | calibration | size, density and infrastructure elasticities; congestion; TFP bounds |
| Land and wages in location | `urban.alpha_w` (0.5), `urban.alpha_z` (0.3), `urban.omega_w` (0.05), `urban.zeta_z` (0.6), `urban.beta_loc` (by sector), `urban.loc_rate` (by sector) | | calibration | firm location logit and its price terms |
| Migration | `urban.sigma` (2.0), `urban.mu` (0.025), `urban.phi_net` (0.3), `urban.phi_dist` (0.3), `urban.phi_am` (0.3), `urban.stay_cost` (3.72; 3.65 from 1972-01), `urban.out_cap` (0.05), `urban.p_form0` (0.6), `urban.lf_part` (0.35), `urban.w_formal` (1.8), `urban.w_inf` (0.9), `urban.crowd_elast` (0.2), `urban.y_rural` (1.0), `urban.omega_h` (0.2) | | calibration | Harris-Todaro destination logit; labour market terms |
| In-situ channel | `urban.beta` (0.8, reporter), `urban.beta_insitu` (0.4) | | calibration | logit shift on the non-farm share |
| Agglomeration diagnostics | `urban.agg_min` (100000), `urban.agg_share` (0.45), `urban.tau_comm` (0.75), `urban.primacy_cap` (0.22) | | calibration / policy | agglomeration test; primacy halt flag |
| Growth poles (`urban.pole.*`, `urban.alpha_pole`, `urban.omega_pole`, `urban.pole_stall_ratio`) | `urban.pole.taluk` (Kochi, Kozhikode, Thiruvananthapuram, Mangalore), `urban.pole.lakh_pa` (66.7 each; 1963-07: 0), `urban.pole.split`, `urban.pole.max_share` (0.5), `urban.pole.infra_share` (0.6), `urban.pole.dep` (0.04), `urban.alpha_pole` (0.25), `urban.omega_pole` (0.05), `urban.pole_stall_ratio` (0.9) | | policy / calibration | Second Plan centres (canon T-0132); package money; pole effects |
| Writeback (`urban.wb.*`) | `urban.wb.age_w` [0.6, 2.0, 2.0, 0.8, 0.2], `urban.wb.sex_w` [1.2, 1.0], `urban.wb.max_share` (0.5) | | calibration | migrant age and sex mix (GUESS) |
| Land and housing (`urban.land.*` and the U2 levers) | `urban.dens0` (3000), `urban.land_elast` (0.7), `urban.dry_share` (0.35), `urban.paddy_ha0` (1050500), `urban.lambda_pad` (0; 2008-01: 0.8), `urban.lambda_pad_ref` (0; 2008-01: 0.8), `urban.chi_z` (0.05), `urban.m_bar` (1.0), `urban.nu_z` (1.0), `urban.land_income_elast` (1.0), `urban.p_agri_growth` (0), `urban.far` (1.0), `urban.hh_size` (5.5), `urban.house_value0` (0.15), `urban.dwelling_cost` (0.12), `urban.cost_share` (0.5), `urban.build_inflation` (0), `urban.delta_h` (0.015), `urban.theta_h` (0.6), `urban.phi_h` (0.5), `urban.ph_y0` (4.0), `urban.ph_y_trigger` (15), `urban.ltv` (0.6), `urban.inf_loan_share` (0.4), `urban.slum0` (0.08), `urban.slum_elast` (1.0), `urban.slum_trigger` (0.25), `urban.xi_r` (0.4), `urban.pub_housing_budget` (0), `urban.muni_*` (see next row) | | calibration / policy | land conversion, paddy protection (policy), dwellings, rents, prices |
| Municipal finance (`urban.muni_*`, `urban.b_bar`) | `urban.muni_cover0` (1.1), `urban.muni_interest` (0.08), `urban.muni_transfer` (0), `urban.muni_flag_share` (0.3), `urban.b_bar` (1.5) | | calibration / policy | revenue cover; bond interest; state transfer to towns (policy, 0); bond cap |
| Census towns (`urban.ct_*`, `urban.census.*`) | `urban.ct_base_date` (1981-12), `urban.ct_conc` (8), `urban.ct_dens_thresh` (400), `urban.ct_lift` (1), `urban.ct_mean_size` (9000), `urban.ct_nonag_thresh` (0.75), `urban.ct_size_share` (0.6), `urban.ct_urb_lift` (0.5) | | calibration | census-town tests (census rule thresholds) and estimates |
| Diagnostics and flags | `urban.primacy_cap`, `urban.muni_flag_share`, `urban.slum_trigger`, `urban.ph_y_trigger` | | policy | only raise halt-card flags; nothing applied |

## Calibration and data
- 1961 urban share 0.1535: Kerala 15.11 percent of 16.90 M plus South Canara about 18 percent of 1.56 M (Neon round 4 and the 1961 census).
- Towns file (Hydrogen round 5): taluk urban shares; scaled to the census share with one kingdom-wide factor (V3-207).
- Railway lines: Hydrogen round 5 (lines 0 to 7 open in 1961; 8 to 10 later).
- Paddy area 1960-61 by district (`paddy_ha0` = 1,050,500 ha) and the taluk split: ESTIMATE from district figures (the taluk split is a GUESS by zone and area).
- Stay cost 3.72: calibrated on 1961-71 only (kingdom urban share 16.18 percent in the engine against 16.24 at the 1971 census); refit 1972-01 to 3.65 (dated).
- Census-town thresholds: census rules (density 400 per km2, male non-farm share 0.75).
- Neon values: `eps`, `eta`, `gamma`, `kappa1`, `kappa2`, `sigma`, `mu`, `phi_net`, `e_lambda`, `alpha_w`, `alpha_z`, `chi_z`, `m_bar`, `nu_z`, `theta_h`, `phi_h`, `ph_y_trigger`, `slum_trigger`, `primacy_cap`, `muni` (`b_bar`), `out_cap`, `xi_r`.
- ESTIMATE or GUESS (many): `circuity`, `graph.k`, `own_area_share`, `v_inter`, `v_intra`, `v_rail`, `rail_*`, `dry_share`, `dwelling_cost`, `house_value0`, `ph_y0`, `slum0`, `wb.age_w`, `wb.sex_w`, `p_form0`, `w_formal`, `w_inf`, `phi_am`, `phi_dist`, `phi_port`, `omega_pole`, `pole.infra_share`, `cover0`, `ct_mean_size`, `ct_size_share`, `ct_urb_lift`, `inland_fish`, `a_urb`, `cong_x0`, `land_elast`, `dens0`. The facts sheet marks each with its own GUESS or ESTIMATE note.
- Pole money: Rs 1,200 lakh in all, 300 a centre, plan 1959-01 to 1963-06 (ASSUMPTION in the lever note: dated to 1963-07 zero).

## Tests
- `sim/tests/test_core_v3_urban.py`: cutover share is the 1961 census and off is the old path; cutover month is neutral and the TFP starts at one; urban share follows the census path and agglomerations form; the TFP hook acts only through the pass and is bounded; poles locate Plan money and do not add it; stabilisers raise flags and apply nothing; the no-black-hole bound is asserted; keyed slots and geography; land and housing default neutral for paddy and lambda blocks conversion; housing and land off use the U1 proxies; municipal finance cover and rationing are bounded; rail shortens travel and the corridor lever acts; census events and overlay.
- `sim/tests/test_core_v3_urbanwb.py`: writeback off has no writeback and cutover is neutral; on moves the cohort by the overlay zero-sum and the urban share agrees; all population views agree and the ledger holds; migrants are younger than the slot; flat weights and shocks keyed.
- `sim/tests/test_migration.py` also refers to the urban core.

## Known faults, held items and policy decisions
- **Engine detail (stale doc):** the `urban_core` docstring says taluk populations are not edited until "the migration core writes them back (held)"; the write-back is on by default (`urban.writeback.on` 1, V3-248). The docstring is out of date.
- **Engine detail (stale doc):** the docstring (and `urban_data`) names `urban_housing.py`, `urban_muni.py` and `urban_census.py`; the plugins are in `urban_ext.py` (`LandHousing`, `Muni`, `Census`).
- **Held (per facts):** mortgage and informal-loan flows from `LandHousing` are published but not posted to the ledger, because the construction demand they finance is already in the construction sector (double count). Posting the difference from the cutover path waits for a housing term in the investment function.
- **Held (per facts):** the Census-town base is `ct_base_date` (1981-12); the functional stock is calibrated on the 1961, 1971 and 1981 censuses, so only growth beyond is added.
- **Policy decision:** `urban.lambda_pad` is 0 until the dated 2008-01 value 0.8 (the Kerala paddy-land law is inside the real crop series; the lever is not a canon choice by itself). `urban.lambda_pad_ref` carries the real path's protection.
- **Policy decision:** `urban.agg_share` is 0.45 against the Neon value 0.25; the facts note says Neon's value chains the whole southern plateau into one 17-percent agglomeration at Kerala densities (V3-215).
- **Policy decision:** `urban.muni_transfer`, `urban.pub_housing_budget` and `urban.far` are policy levers at zero or one; the stabilisers only raise flags and apply nothing.
- **Policy decision:** `urban.corridor_speed` is a user lever (north-south spine; 1 = no fast coastal corridor).
- **Estimate (held):** `urban.stay_cost` is calibrated on 1961-71 (dated refit at 1972-01).
- **No ASSUMPTIONS entry found (per facts):** V3-2, V3-208, V3-226 (urban_ext: V3-216, V3-218, V3-226). These citations need checking against the register before they are relied on.
- **Engine detail:** the migration network term `phi_net ln(1 + Mst/N)` uses the cumulative migrant stock; the out-cap (`out_cap`) rescales all outflows of a taluk when binding.
