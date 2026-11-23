# health_core (`sim/kerala_sim/core_v3/health_core.py`)

**Switch:** `health.on` (default 1; 0 = reports only in `m["health"]`, nothing reaches demography or the wage bill; the old path bit for bit).
**V3-n:** V3-79 (hooks, neutrality, seeds and levers), V3-80 (data choices), V3-81 (education structure, used for doctors), V3-82 (money, no double count), V3-83 (capital driver), V3-84 (literacy link, read by other cores). **Design source:** `collab/core-v3/HEALTH-EDUCATION.md` (Neon round 8 section 1 for the mortality and fertility forms; Hydrogen round 8 1A-1D for data).

## Purpose
Models Kerala's public health system and what it does to mortality, fertility and epidemic deaths, by taluk slot and division. Access to beds, PHCs, doctors and nurses, water and sanitation, nutrition, women's literacy and income set the mortality factors by age bracket; fertility responds to income, schooling, outlay on family planning and perceived infant survival. The core also builds capital and staff from the Plan's completed spending and posts only the pay deviation from the 1961 path to the public wage bill.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `B`, `P`, `D`, `N` | 80 slots, count (scaled to model population) | beds, PHCs, doctors, nurses |
| `B0`, `P0`, `D0`, `N0`, `pop0` | same | cutover values (ratio base) |
| `aD`, `aN`, `aP` | Leontief coefficients | beds-equivalent per doctor, per nurse, per PHC (`aP` = `health.a_phc`) |
| `water`, `san` | share of households, 0-1 | safe water, sanitation, per slot |
| `E[v]` for cholera, smallpox, malaria | 0-0.99, per slot | campaign effectiveness (stock) |
| `waves` | list of [division, size, duration, age] | outbreak waves (ensemble only) |
| `epi_months`, `eradicated` | counter, bool | smallpox eradication test (24 months with E > 0.95 in all slots) |
| `F[b]` for inf, chd, mat, adu | 4 divisions | mortality factors (1.0 = 1961) |
| `S_bar`, `S0`, `imr_d` | 4 divisions | perceived infant survival (lagged) and monthly IMR |
| `f_fert` | 4 divisions | fertility factor |
| `mort_extra` | 4 x 101 ages | mortality multiplier by age and division |
| `ring` (beds, phc, nurses, water) | lists of `lag` months | time-to-build queue for completions |
| `w_unit` | Rs lakh a month per head (doctor, nurse, support) | pay per head, solved so the seed bill is `wage_share` of health revenue |
| `pay_extra` | Rs lakh a month | pay deviation from the 1961 path |
| `i_y`, `i_rice`, `i_other`, `i_ration` | `Idx12` 12-month means | drivers (real consumption per head, rice and other food per head, ration fraction) |
| `births_ring`, `deaths_ring`, `pop_ring` | last 12 months | for annualised vital rates |
| `drug_fx` | Rs lakh a month | imported-drug money (published only, held) |

## Model
- Mortality: multiplicative ratio-to-cutover elasticity model (Neon round 8 section 1; access, water, nutrition, literacy, income by age bracket). Source: `HEALTH-EDUCATION.md`.
- Access: Leontief min of physical (beds + a_phc PHCs) and staff (doctors, nurses) arms, with a pooled catchment share (ad hoc, stands for a held travel-decay matrix).
- Nutrition: logistic in calories around C* (Neon). Water: ad hoc weighted index (0.6 water, 0.4 sanitation).
- Epidemics: campaign stock relaxing to a target (partial adjustment, rate `delta`); seasonal expected deaths; Poisson outbreak starts and gamma wave sizes (ensemble only).
- Fertility: exponential factor on income, schooling, infant survival (lagged, 1/48 a month) and family-planning outlay (Neon 1.4).
- Capital: stock-flow with depreciation and time-to-build rings fed by plan completions; pay: ad hoc deviation from the 1961 reference path.

## How it works (each month; yearly steps marked)
**Calibration** (`calibrate`, once): slots are split by population x region tilt (`health.region_tilt`) and the seeds (`health.seed.*`, real Kerala 1961 counts) are scaled by population over `health.pop_real0`. `aD`, `aN` make the staff arm (1 + `staff_slack`) x the physical arm at the seed, so beds bind first. `E0` and `E` per disease from `health.epi`. `base` = access at psi 1 (for the access ratio). Capital gross adds: `gross` = (`adds0`/12 + depreciation x stock) x scale. `support0` = `support_per_bed` x beds. `w_unit` as above. `tfr0` is the legacy kernel's ASFR-based TFR (5.1 if no legacy core).

**Before demography** (`rates`, every month; V3-79):
1. `psi` (drug availability) = 1 - `omega_imp` x (1 - min(1, max(`drug_floor`, 1 - lic))), where `lic` is the licence-cut history.
2. Access per slot: `A = psi x min(B + aP x P, aD x D + aN x N) / population`. A share `catchment_mix` of each slot's access is replaced by its division's pooled access.
3. Ratios to the cutover: `ratio_A = A/A0`; `ratio_W = (0.6 water + 0.4 san)/(cutover)`.
4. Nutrition ratio: `N_ratio = sig(eta_n (kcal0 x cal_idx - kcal_star)) / sig(eta_n (kcal0 - kcal_star))`, with `cal_idx = rice_share x ((1 - ration_share) i_rice + ration_share i_ration) + (1 - rice_share) i_other` (a logistic, `sig` from education_core).
5. Mortality factor per slot and bracket b (inf, chd, mat, adu): `slot_f = ratio_A^(-beta_access) x ratio_W^(-beta_water) x N_ratio^(-beta_nutr)`; division value = population-weighted mean (`_agg`); times `exp(-beta_lit x (L_F - L_F0))` (L_F = women's literacy 15-49 from the education core) and `y^(-beta_inc)`; clipped to [`f_min`, `f_max`].
6. Epidemics (V3-79): for each disease, campaign effectiveness target `eq = 1 - (1 - E0)/eff`, `eff = campaign[v] x (P/P0 x pop0/pop)^0.3 x psi`; `E += delta x (clip(eq, 0, 0.99) - E)`. Deaths per slot per month: `cur = deaths0 x scale x pop/pop0 / 12 x season[month] x risk x (1 - E)/(1 - E0)`; `risk` is 1 except cholera (water-based). The deviation from the 1961 seasonal level (`cur - ref`, where `ref` uses E = E0) is summed by division into `ex`. Smallpox is set to 0 after eradication (24 months with E > 0.95 in every slot).
7. Outbreak waves (only if `sim.shocks`; ensemble): Poisson starts per disease at `outbreak_rate x risk`; wave size `outbreak_deaths x scale x Gamma(2, 0.5)`, capped at `outbreak_cap` x division population; 3 to 6 months, sine-shaped; added to `ex`.
8. Epidemic factor by division: `epi_f = 1 + ex / base_deaths_div` (`base_deaths_div` = `cdr0`/1000/12 x division population).
9. Mortality by single age: `me[d, 0] = F_inf`; `me[d, 1:5] = F_chd`; `me[d, 5:] = F_adu`; ages 15-49 use `F_adu^(1 - maternal_w) x F_mat^maternal_w`; all multiplied by `epi_f`; clipped to [`f_min`, `f_max`] (`mort_extra`).
10. Fertility (V3-79): `imr_d = imr0 x F_inf x epi_f`; `S_bar += lam_s x ((1 - imr_d/1000) - S_bar)` (lam_s = 1/48). `dY` = women's schooling-years index minus cutover. `expo = (gY + kM aM) dY + gS (S_bar - S0)`. `fp_term = gFP (ln(1 + fp_index x fp_scale) - ln(1 + fp_index_at_cut x fp_scale))`. `f_fert = exp(-(expo + fp_term))`, clipped to [`fert.floor`/TFR0, 1.5].
11. Drug money: `drug_fx = drug_cost0 x scale x pop/pop0 / 12 x drug_fx_share x E x import_world`. Published only.
12. If `health.on` = 1: `m["health_mort"] = mort_extra` and `m["health_fert"] = f_fert`. These are read by `Demography.step_cohort` (`demography.md`).

**After demography and the Plan** (`after`):
13. Capital completions (yearly plan index `pidx` = `edu_plan_real`, applied monthly): each ring appends `pidx` and pops the oldest. Beds: `B = (1 - dK) B + gross_beds x cb x w_pop_tilt`; PHCs likewise; nurses `N = (1 - dN) N + gross_nurses x cn x w_pop`; doctors `D = (1 - dN) D + doc_share x grads_q4 x w_pop` (graduates from education_core). `w_pop_tilt` = population x (pc/pc_mean)^(-`need_tilt`).
14. Water and sanitation: `water += adds0.water/12 x cw x gap / mean(gap)`, capped at 1 (gap = 1 - water, over ok slots); sanitation likewise.
15. Vitals (12-month rolling): `cbr` and `cdr` = 12-month births or deaths / mean population x 1000 x 12 / count. `imr` = division-population-weighted `imr_d`. `e0` from the legacy `rates_full.mx` times the health mortality multiplier (`life_expectancy`). `mmr` = `mmr0` x mean `F_mat`. `tfr` = `tfr0` x mean `f_fert`.
16. Pay (V3-82): `g_ref = (1 + pub.emp_growth)^((t - 1)/12)`; `pay_extra = [(D_start - D0 g_ref) w0 + (N_start - N0 g_ref) w1 + (sup - support0 g_ref) w2] x pay_idx`, using opening stocks of the month. Zero in month 1.
17. `m["health"]` is written (IMR, CBR, CDR, e0, MMR, TFR, stocks, factors, epidemic deaths per year, `drug_fx_lakh`, `pay_extra`, revenue, waves).

**Money** (`money`, after `fiscal.plan`): if `health.on` and not `payroll_on`, `m["W_pub"] += pay_extra` (V3-254: the payroll core carries the staff otherwise).

**Record** (`record`): pushes the drivers into the 12-month indices (real consumption per head, rice and other food per head, ration fraction).

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| `s.pop.n`, `s.pop.div_of_slot` | population by slot, division |
| `s.cal["cdr0"]` | base crude death rate (epidemic base) |
| `m["C_total"]`, `m["cpi"]`, `m["D_real"]`, `m["ration_frac"]` | drivers (recorded) |
| `m["births"]`, `m["deaths"]` | vitals (after) |
| `m["E"]`, `m["import_world"]` | drug money |
| `m["payroll_on"]`, `m["W_pub"]`, `m["pay_idx"]` | pay (money) |
| `edu` (education core): `lf_div`, `yf_div`, `grads["q4"]`, `lf_ref`, `yf_ref` | literacy, schooling, medical graduates |
| `h["lic"]`, `h["edu_plan_real"]`, `h["Ye"]` (history) | licence cut, Plan index |
| `sim.rng("health")` | outbreak draws (ensemble only) |
| `sim.demography.core.rates_full` | legacy ASFR, mx (TFR0, e0) |
| levers | about 90 `health.*` levers (section below), `pub.emp_growth`, `education.college` |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| demography (`step_cohort`) | `m["health_mort"]` (4 x 101), `m["health_fert"]` (4), only when `health.on` = 1 |
| fiscal / ledger | `m["W_pub"]` += `pay_extra` (only the deviation; not a new ledger line) |
| reporting | `m["health"]` dict (see section 16) |
| payroll core | `m["health_pay_extra"]` (when `payroll_on`) |
| other cores | literacy-scale readers (V3-84; not in this file) |

## Levers
Key levers (about 90 `health.*` in total; the list below covers those read in the code):
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `health.on` | 1 | switch | policy | 1 = factors reach demography and the pay deviation posts |
| `health.beta.access` | 0.33, 0.26, 0.52, 0.215 | elasticity (inf, chd, mat, adu) | calibration | Neon round 8 mid-points |
| `health.beta.water` | 0.25, 0.30, 0.075, 0.125 | elasticity | calibration | Neon mid-points |
| `health.beta.nutrition` | 0.425, 0.525, 0.30, 0.25 | elasticity | calibration | Neon mid-points |
| `health.beta.literacy` | 0.75, 0.65, 0.475, 0.20 | per +1.0 women's literacy | calibration | exponent on the literacy gap |
| `health.beta.income` | 0.06, 0.06, 0.045, 0.075 | elasticity | calibration | income acts mostly through nutrition, water, access |
| `health.a_phc` | 30.0 | beds per PHC | calibration | physical arm weight (GUESS) |
| `health.staff_w` | 0.6, 0.4 | weights | calibration | doctors, nurses in the staff arm (GUESS) |
| `health.staff_slack` | 0.15 | share | calibration | staff arm above physical arm at seed (GUESS) |
| `health.catchment_mix` | 0.3 | share | calibration | pooled share of access (GUESS; stands for a held travel matrix) |
| `health.dK` | 0.0025 | a month | calibration | depreciation of beds and PHCs (about 3 percent a year) |
| `health.dN` | 0.003 | a month | calibration | attrition of doctors and nurses (GUESS) |
| `health.lag` | beds 30, nurses 24, phc 15, water 36 | months | calibration | time-to-build (Neon: PHCs 12-18; hospitals and waterworks 24-48) |
| `health.adds0` | beds 801, doctors 84, nurses 146, phc 8; water 0.0078, san 0.004 | a year at plan index 1 | calibration | 1960-70 net pace (Hydrogen 1C, 1D) |
| `health.seed` | beds 14476, doctors 1016, nurses 1596, phc 94 | count, real Kerala 1961 | calibration | 1961 government counts (Hydrogen 1C) |
| `health.epi` | cholera E0 0.3, deaths0 185, delta 0.03, outbreak_rate 0.1, outbreak_deaths 1500; malaria E0 0.6, deaths0 32, delta 0.03, outbreak_rate 0.03, outbreak_deaths 300; smallpox E0 0.4, deaths0 940, delta 0.03 | keys | calibration | deaths0 Hydrogen 1D; outbreak keys GUESS |
| `health.seed.water`, `health.seed.san` | per division; 0.1 | share of households | calibration | 1961 water (Hydrogen 1D); sanitation GUESS |
| `health.region_tilt` | per division | relative per head | calibration | Malabar lagged (GUESS) |
| `health.need_tilt` | 0.3 | exponent | policy | 0 = capacity pro rata to population; 1 = to least capacity |
| `health.campaign` | cholera 1.5, smallpox 6.0, malaria 3.0 | effort vs 1961 | policy | campaign effort; NSEP and NMEP not built in |
| `health.epi` | per disease (E0, delta, deaths0, outbreak_rate, outbreak_deaths) | keys | calibration | deaths0 Hydrogen 1D; outbreak keys GUESS |
| `health.outbreak_cap` | 0.005 | share of division | calibration | wave cap (Neon failure mode 5) |
| `health.drug_floor` | 0.9 | share | policy | priority floor for essential drugs (Neon failure mode 4) |
| `health.omega_imp` | 0.6 | share | calibration | share of drug availability from imports (Neon 0.5-0.7) |
| `health.drug_cost0`, `health.drug_fx_share` | 106.0; 0.42 | Rs lakh a year; share | calibration | drug spend and imported share (published, held) |
| `health.kcal0`, `health.kcal_star`, `health.eta_n` | 1950; 1850; 0.004 | kcal a day; per kcal | calibration | nutrition logistic |
| `health.rice_cal_share`, `health.ration_cal_share` | 0.7; 0.15 | share | calibration | calorie shares (GUESS) |
| `health.fert` | gY, aM 0.3, gS, gFP 0.22, lam_s 1/48, floor 0.8, fp_scale 1.0, kM | see keys | calibration | Neon 1.4 mid-points; kM GUESS |
| `health.fp_index` | 2.0 | index (1 = 1961) | policy | dated family-planning outlay |
| `health.imr0` | 93.0 | per 1000 births | calibration | 1961 IMR (Hydrogen, V3-80) |
| `health.mmr0` | 366.0 | per 100,000 | calibration | reported only |
| `health.maternal_w` | 0.08 | share | calibration | maternal weight in ages 15-49 (GUESS) |
| `health.f_min`, `health.f_max` | 0.2, 3.0 | factor | calibration | bounds on every mortality factor |
| `health.wage_share`, `health.pay_rel`, `health.support_per_bed` | 0.55; (4.0, 1.5, 1.0); 1.5 | share; relative; heads | calibration | pay bill (GUESS for pay ratios) |
| `health.seed.rev_lakh`, `health.pop_real0` | 528.6; 16,904,000 | Rs lakh a year; persons | calibration | 1961 health revenue; population scale |
| `pub.emp_growth` | 0.01 | a year | policy | public employment growth for the pay reference path |

## Calibration and data
- Seeds: Hydrogen round 8 1C (beds, PHCs, doctors, nurses, interpolated 1960-65) and 1D (water 24.2 percent; epidemic deaths); PHCs 94 (Hydrogen), not Neon's dispensary-inclusive 370 (V3-80).
- IMR 93 (1961): Hydrogen 98 (1960) and 74 (1965), interpolated; Neon's 66 rejected (V3-80). MMR 366 (interpolated; reported only).
- Campaign values (1.5, 6.0, 3.0) are policy, relative to 1961; the real NSEP (from 1962) and NMEP are not in the model (V3-79).
- Guesses (marked GUESS in the file): `catchment_mix`, `staff_slack`, `staff_w`, `maternal_w`, `pay_rel`, `region_tilt`, `rice_cal_share`, `ration_cal_share`, `kcal0`, `dN`, `kM`, `wage_share`, `support_per_bed`, `outbreak_*`, `seed.san`, `drug_cost0`, `a_phc`.
- Neon mid-points for elasticities (beta values, fert forms); Neon's literature is unchecked (lever note).
- Seeds are scaled by population over 16.904 M (about 1.35).

## Tests
`sim/tests/test_core_v3_health.py` (9 tests):
- `test_off_is_the_old_path`, `test_cutover_is_neutral`: switch off and month 1 equal the old path.
- `test_on_acts_after_the_cutover`, `test_ledger_checks_stay_small`.
- `test_more_beds_water_literacy_lower_infant_mortality`, `test_fewer_drugs_and_staff_raise_mortality`: direction tests on the mortality factors.
- `test_fertility_falls_with_outlay_and_schooling`.
- `test_smallpox_eradication_is_irreversible`.
- `test_draws_are_keyed_and_only_in_ensembles`: outbreak draws only with shocks.
`sim/tests/test_health.py` tests the legacy T-0054 health engine (`engines/health.py`), not this core.

## Known faults, held items and policy decisions
- Engine fault (known, not fixed; V3-83): in the v3 baseline the gate completes nothing after 1966 (licence cut 0.4, Plan unspent), so beds peak near 1968. Recorded as the known mid-1960s stall; cause not traced in this page (see `project_gate.md`).
- Held (HEALTH-EDUCATION.md, V3-82): provider logit, user fees and Ayurveda; imported drugs as a money flow (`drug_fx_lakh` published, not posted); campaign and family-planning cost; filaria disability and `h_prod`; travel-decay matrix (replaced by `catchment_mix`); private and mission wages.
- Held: the crude-rate demography path (`demog.cohort = 0`) is not wired (HEALTH-EDUCATION.md).
- Policy decision: `health.on` default 1 (user, 2026-11-22).
- Policy decision: campaign effort and `fp_index` are dated policy levers (V3-79), not state-driven.
- Bug or weak choice: `maternal_w` applies the maternal factor to ages 15-49 without a sex axis (kernel hook limit, V3-79). MMR is reported only.
- Weak (V3-80): Neon's gS is read as an exponent per unit (see V3-80 text).
- Source: ASSUMPTIONS V3-79 to V3-84; HEALTH-EDUCATION.md; COVERAGE.md ("health" row: held provider logit, filaria).
