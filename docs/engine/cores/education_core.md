# education_core (`sim/kerala_sim/core_v3/education_core.py`)

**Switch:** `education.on` (default 1; 0 = reports only, the old path bit for bit; `lit_scale` returns 1.0).
**V3-n:** V3-79 (hooks, `on`), V3-80 (data choices, enrolment, teachers, aided rules, literacy stock), V3-81 (education structure: stages, colleges, skill stocks, graduate unemployment), V3-82 (money: only the pay deviation is posted), V3-84 (literacy link to other cores). **Design source:** `collab/core-v3/HEALTH-EDUCATION.md` (Neon round 8 section 2; Hydrogen round 8 2A-2D for data).

## Purpose
Models Kerala's schooling system and the literacy and schooling stocks it produces, by taluk slot, sex and five-year band: enrolment in three school stages (lower primary, upper primary, high school) from a June participation decision, the teachers and seats that bound it, the colleges and skill stocks that feed graduate employment, and the aided-school agitation that slows hiring. The literacy ratio it publishes is read by labour, diffusion, statecap, culture and groups, and the schooling years feed health's fertility factor.

## Model
- Participation: logit choice model (Neon round 8 section 2, log-odds per unit of fee burden, child wage, parents' literacy, returns and a trend; `phi`, `gamma`). Desired participation is approached by partial adjustment (`adjust`, June only).
- Enrolment: capacity-capped by seats (min of demand and teachers x pupils per teacher x shift stretch); ad hoc rationing.
- Teachers: stock with attrition and hiring toward a pupil-teacher target (partial hiring at `hire_speed`), pools fed by training colleges (TTC, 24 months; B.Ed, 12 months); payroll ceiling (ad hoc).
- Quality: `q = 1/(1 + (PTR/PTR*)^2)` (Neon quality reference, `ptr_star`).
- Literacy and schooling: cohort stocks aged by the 1/60 band rule (same as demography), entry at age 10 from the youngest cohort's level and LP completion (`comp / comp0` x quality); campaign adds literates (policy lever).
- Colleges and skills: intake grows with the Plan (stock-flow with lags); skill stocks with career exit; graduate unemployment `u = 1 - employment/stock`, employment elastic to real GDP (`emp_elast`).
- Aided agitation: an index of the gap in appointments and grants against the cutover, with a threshold and days lost (ad hoc, Neon 2.2 form in the design note).

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `LIT` | slots x 21 bands x 2 sexes, persons literate | literacy cohort stock |
| `YR` | slots x bands x sexes, schooling years x persons | schooling-years stock |
| `p0`, `p`, `p_des` | 3 stages x slots x 2 sexes | net participation: cutover, current, desired |
| `gmax` | 3 stages | GER ceiling over net participation |
| `T` | 3 stages x slots, teachers | teachers by stage (`T0` = cutover total) |
| `pool` | 2 (TTC, B.Ed) | trained teachers waiting |
| `ring_ttc`, `ring_bed` | lists | training pipelines |
| `enr` | 3 x slots x 2 | enrolment |
| `qrel` | 3 | quality relative to cutover |
| `days` | share | aided-school days factor (1 = no loss) |
| `comp_ring`, `yr_ring` | lists (48, 60 months) | LP completion and schooling index history |
| `col[stream]` | intake, outturn, lag, seats, ring_in | arts, tech, med colleges |
| `skill`, `emp`, `u`, `ubar` | per quality class q1-q4 | skill stocks, employment, unemployment (current and 12-month mean) |
| `apol` | per managing body | aided agitation by body |
| `lit_ratio`, `lit5`, `lit7` | ratio to cutover; literacy shares | published literacy |
| `pay_extra` | Rs lakh a month | pay deviation (posted to `W_pub`) |
| `flow` | dict | literacy flows: entry, campaign, death, change |

## How it works (each month; yearly steps marked)
**Calibration** (`calibrate`, once):
1. Literacy seed by division x sex (Hydrogen 2A crude rates, put on the 5+ base by `education.seed.to5`), solved to a single-age profile with `education/stock.py`; `LIT` = band literacy x persons.
2. Participation seed: GER from Hydrogen 2B enrolment (`seed.enrol_k`) over eligible persons (`_eligible`: LP = 0.8 of band 5-9; UP = 0.6 of band 10-14; HS = 0.4 of band 10-14 plus 0.2 of 15-19); `p0 = min(0.98, GER/gmax)` x division relative literacy^`region_exp`, renormalised to the state.
3. Teachers by stage from `seed.teachers` (per eligible share); `ptr0` = enrolment per teacher; `q0` = quality at the cutover.
4. Completion ring of 48 months at the seed; schooling ring of 60 months.
5. Pay: `w_unit` = `seed.edu_rev_lakh` x `seed.teacher_share` x scale / 12 / teachers (Rs lakh a month per teacher).
6. Colleges, skill stocks `skill[q]` = outturn x `career_years`; `emp0` = skill x (1 - u0).

**Before demography** (`step`, each month):
7. Aided agitation (V3-80): for each body b, `a_b = share_b x max(0, lam_appt (rho - max(rho0, tol_b)) - lam_grant (g_maint - g_maint0))`; total `apol_sum`. Days factor: `days = 1 - min(0.5, kdays x max(0, apol_sum - threshold) x aided_share)`.
8. Colleges: seats grow `seats *= 1 + seat_growth_k/12 x plan_idx` (lagged `seat_lag`); intake = `intake x seats`; outturn = intake x (`outturn/intake`) after the stream's lag.
9. Teacher pipelines: `pool[0] += ttc_rate x (T0_LP + T0_UP)/12 x ttc_mult` (after `ttc_lag`); `pool[1] += ttc_rate x T0_HS/12 x ttc_mult` (after `bed_lag`).
10. June only (`_june`): logit participation `lp = logit(p0) - phi_fee x f_rel - phi_child[st] x (wage/y - 1) + phi_par x (lpar - lpar0) x (1 or 0.5 for LP) + phi_ret x (rexp - 1) + gamma[st] x years`; `f_rel` = (fee - fee at cut)/(income_month0 x y). `p_des = sig(lp)`; `p += adjust x (p_des - p)`, clipped [0.01, 0.995]. `rexp` = return index from graduate unemployment (`psi_u`), clipped [0.5, 1.5].
11. Teachers (`_teachers`, every month): desired enrolment `des = sum p_des x gmax x eligible`; hires need = max(0, des/ptr_target - T) x `hire_speed` + `delta_t`/12 x T (attrition); capped by the pools and the payroll room (`payroll_cap_rel` x `pay_share0` x revenue - pay, over the unit wage). Teachers `T = (1 - delta_t/12) T + hires`, allocated to slots by gap. Freeze when `apol_sum` > `freeze_at`.
12. Enrolment: `cap = T x ptr0 x seat_slack x shift x days`; `enr = p x gmax x eligible x min(1, cap / demand)`.
13. Quality: `ptr = enr / T`; `q = 1/(1 + (ptr/ptr_star)^2) x days`; `qrel = q/q0`.
14. Skills (`_skills`): `skill[q] = skill[q] (1 - career_years^-1/12 - emig_rate/12) + grads[q]` (grads from colleges and matriculation pass rate `q1_pass` for q1); `emp[q] = emp0 x gdp_index^emp_elast`; `u = clip(1 - emp/skill, 0, 0.95)`; `ubar += lam_r (u - ubar)`.

**After demography** (`after`, the literacy and schooling stocks age against the new population):
15. LP completion ring (48 months) = `ner x ret`, with `ret = sig(logit(ret0) + ret_load x mean(logit p_UP - logit p0_UP))`; `ratio = comp/comp0 x (0.75 + 0.25 qrel_LP)`.
16. Entry level at age 10: `ent = min(0.995, entry_l x ratio)`; band 1 literacy `l1 = r1 x ent`.
17. Literacy stock: `age_share` moves 1/60 of each band up; the entry band takes `(Xa + n1/60 (ent - l_prev1))/na`; band 0 = 0; band 1 = `l1`; `X_new = share x n_new`; campaign adds `campaign/12 x (n - X)` for bands 3-11 (policy, 0 by default). `flow` records entry, campaign, death and change.
18. Schooling years: index `yi` from enrolment per stage vs eligible; 60-month mean `yr_idx`; the entry band takes `y_entry0 x yr_idx` per cohort; `YR = share x n_new`.
19. Published literacy: `lit5` (5+), `lit7` (7+). `lit_ratio_new = lit5 / lit0`.
20. Pay deviation (V3-82): `ref = T0 x (1 + pub.emp_growth)^((t - 1)/12)`; `parity = 1 + aided_share x (pi_parity/pi_parity_at_cut - 1)`; `pay_extra = sum(T_start x parity - ref) x w_unit x pay_idx`.
21. `_publish` writes `m["education"]` (enrolment, GER, teachers, PTR, literacy by sex, skills, unemployment, budget heads, `apol`, `flow`) and `m["edu_lit_ratio"]` when on.

**Money** (`money`, after `fiscal.plan`): if `education.on` and not `payroll_on`, `m["W_pub"] += pay_extra` (`edu_pay_extra` recorded). V3-254: the payroll core carries teachers otherwise.

**Record** (`record`, end of month): pushes income per head (`idx_y`) and wage index (`idx_w`); `h["edu_plan_real"]` = gate completions (or Plan budget deflated) / `Plan0`; `h["edu_gdp_idx"]` = 12-month mean real GDP index; `lit_ratio` takes the new value (lagged one month).

**Readers:** `lit_scale(sim)` returns `lit_ratio` (1.0 while off); `yf_div()` and `lf_div()` give schooling years and literacy of women 15-49 by division (references set once) to health_core.

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| `s.pop.n`, `s.pop.div_of_slot` | population by slot, band, sex |
| `m["C_total"]`, `m["cpi"]`, `m["wi"]` (history), `m["gate_compl_real"]` or `m["Plan"]`, `m["gdp"]` | drivers (recorded) |
| `h["fy"]`, `h["pay_idx"]`, `h["cpi_hist"]` | revenue and pay index |
| `h["edu_plan_real"]`, `h["edu_gdp_idx"]` | Plan index and GDP index (set in `record`) |
| `m["payroll_on"]`, `m["W_pub"]` | money |
| `sim.cut` | the cutover for lever references |
| levers | about 50 `education.*` levers plus `pub.emp_growth` and `education.college`, `education.apol`, `education.phi`, `education.fee` |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| labour, diffusion, statecap, culture, groups | `m["edu_lit_ratio"]` via `lit_scale` (multiplies the literacy they already read) |
| health_core | `yf_div()`, `lf_div()` (schooling years, literacy of women 15-49) and `grads["q4"]` (medical graduates) |
| fiscal / ledger | `m["W_pub"]` += `pay_extra` (only the deviation; the payroll core takes over when on) |
| reporting | `m["education"]` dict (always); `m["edu_pay_extra"]` |
| society (land_society_core) | literacy stocks read by reference (not traced here) |

## Levers
Key levers (about 50 `education.*` in the code path; the full set is in `core_v3.yaml`):
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `education.on` | 1 | switch | policy | 1 = literacy ratio reaches other cores; pay deviation posts |
| `education.phi` | fee 3.0, child (LP 0.1, UP 1.0, HS 1.0), par 1.6, ret 0.5 | log-odds per unit | calibration | Neon 2.1 mid-points; fee and return weights GUESS |
| `education.gamma` | LP, UP, HS 0.0 | log-odds a year | policy | community-reform trend; none by default |
| `education.adjust` | 0.5 | share of gap a June | calibration | speed to desired participation (GUESS) |
| `education.fee` | 0 (HS 3.0 before 1969-07) | Rs a month | policy | free LP and UP under 1958 Act; HS fee abolished July 1969 |
| `education.child_wage_mult` | 1.0 | multiplier | policy | child-labour wage test |
| `education.income_month0` | 50.0 | Rs a month | calibration | income a fee is measured against (GUESS) |
| `education.ptr_star`, `education.ptr_target_mult` | 35.0; 1.0 | pupils per teacher; multiplier | calibration; policy | quality reference; government target |
| `education.seat_slack`, `education.shift` | 1.1; 1.25 | factor | calibration | seats over cutover; shift stretch (Neon) |
| `education.delta_t`, `education.hire_speed` | 0.03 a year; 0.1 | rate | calibration | teacher attrition; hiring speed (GUESS) |
| `education.ttc_rate`, `ttc_lag`, `ttc_mult`, `bed_lag` | 0.075; 24; 1.0; 12 | share a year; months; multiplier; months | calibration; policy | training pipelines (GUESS for rate) |
| `education.payroll_cap_rel` | 1.6 | ratio | policy | teacher pay cap against cutover revenue share (GUESS) |
| `education.apol` | bodies (church 0.4, muslim 0.1, nss 0.2, other 0.2, sndp 0.1; tolerances 0.3-0.5), freeze_at 0.15, kdays 2.0, lam_appt 1.0, lam_grant 0.5, threshold | keys | calibration | aided agitation; body shares GUESS |
| `education.rho_appt`, `education.g_maint` | 0.45; 1.0 | share; index | policy | state control of appointments; grant index |
| `education.pi_parity`, `education.phi_direct` | 0.8; 1.0 | ratio; share | policy | aided pay vs government; direct salary payment |
| `education.college` | arts intake 14200 / outturn 7850 / lag 36; tech 2670 / 1660 / 30; med 250 / 165 / 60 | count a year (real 1961) | calibration | Hydrogen 2C; lags Neon mid-points |
| `education.seat_growth` | arts 0.06, tech 0.04, med 0.05 | a year at plan index 1 | calibration | seat growth (GUESS) |
| `education.seat_lag` | 36 | months | calibration | college build time |
| `education.career_years` | 25 | years | calibration | working life of a graduate |
| `education.u0` | q1 0.10, q2 0.10, q3 0.05, q4 0.02 | share | calibration | graduate unemployment at cutover (GUESS) |
| `education.emp_elast` | 1.0 | elasticity | calibration | employment against real GDP (GUESS) |
| `education.emig_rate` | 0.0 | a year | policy | skilled emigration; held at 0 |
| `education.psi_u`, `education.lam_r` | 0.5; 0.0278 | share; a month | calibration | return weight on unemployment; adaptation (Neon 1/36) |
| `education.campaign` | 0.0 | share of illiterate adults 15-59 a year | policy | adult literacy campaign |
| `education.ret0`, `education.ret_load` | 0.75; 0.6 | share; weight | calibration | LP retention; loading on UP participation (GUESS) |
| `education.overage`, `education.region_exp` | 0.15; 0.5 | share; exponent | calibration | over-age share (GUESS); regional literacy tilt (GUESS) |
| `education.gmax` | LP 1.12, UP 1.0, HS 1.0 | GER | calibration | ceiling over net (GUESS) |
| `education.yrs_per_lit` | 5.0 | years | calibration | schooling years per literate (GUESS) |
| `education.seed.*` (enrol_k, teachers, lit_crude, to5, edu_rev_lakh, teacher_share, teachers_mgmt) | Hydrogen 1961 values | counts; percent; Rs lakh | calibration | seeds |
| `education.pop_real0` | 16,904,000 | persons | calibration | seed scale |

## Calibration and data
- Hydrogen round 8 2A (literacy, crude rates, put on the 5+ base with `seed.to5`: 64.89 / 54.97 male, 45.56 / 38.90 female), 2B (enrolment, teachers), 2C (colleges, education revenue, teacher salary share 0.812), 2D (fees; abolition from July 1969).
- Teachers 100,950 (Hydrogen), not Neon's 110k (V3-80).
- The 1981 flag: 78.85 is the 7+ figure and 70.42 the crude rate (V3-80).
- Neon mid-points for `phi`, `ttc`, `bed_lag`, `seat_lag`, lags, and `ptr_star` (V3-80, V3-81).
- Guesses (marked in the file or yaml): `adjust`, `income_month0`, `hire_speed`, `payroll_cap_rel`, `seat_growth`, `u0`, `emp_elast`, `ret0`, `ret_load`, `overage`, `region_exp`, `gmax`, `yrs_per_lit`, `apol` body shares and tolerances, `rho_appt` 1961 level, `pi_parity` 1961 level.

## Tests
`sim/tests/test_core_v3_education.py` (9 tests):
- `test_off_is_the_old_path`, `test_cutover_is_neutral`: switch off and month 1 neutral.
- `test_literacy_ratio_is_lagged_and_read`: `lit_ratio` lags one month and is read by others.
- `test_ledger_checks_stay_small`.
- `test_literacy_stock_is_conserved_and_bounded`.
- `test_campaign_adds_literates_and_nothing_else_does_it_by_jump`.
- `test_fees_and_child_labour_cut_enrolment_and_parents_literacy_raises_it`: direction tests on participation.
- `test_teacher_pool_and_seats_bind`.
- `test_parity_agitation_and_pay_deviation`.
- `test_graduate_unemployment_rises_when_seats_outgrow_jobs`.

## Known faults, held items and policy decisions
- Held (COVERAGE.md "education" row, HEALTH-EDUCATION.md): emigration of skilled stocks (`emig_rate` 0; `project_gate`'s Gulf skills carry emigration until the migration step), aided money routing (REV heads and grant-in-aid split published but not posted), campaign money.
- Policy decision: `education.on` default 1 (user, 2026-11-22). HEALTH-EDUCATION.md line 3 still says the defaults are 0; that line predates the user's decision and is stale.
- Policy decision: the fee abolition (July 1969) and `pi_parity` 0.8 are dated or policy levers.
- Weak (GUESS): aided-body shares and tolerances (no Hydrogen split); `income_month0`; `phi` fee weight and return weight.
- Engine note: the teacher ceiling is ad hoc (payroll cap). The participation-desired path reads lagged drivers, so month 1 equals the cutover.
- Source: ASSUMPTIONS V3-79 to V3-82, V3-84 (literacy link); HEALTH-EDUCATION.md; COVERAGE.md (education row).
