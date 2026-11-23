# payroll_core (`sim/kerala_sim/core_v3/payroll_core.py`)

**Switch:** `payroll.on` (default 1; 0 = `pub.emp_growth` carries the public wage bill and the public-administration employment, bit-identical).
**V3 numbers:** V3-254 (see `collab/core-v3/ASSUMPTIONS.md`). **Design source:** Neon round 12 section 4 (review points 2, 6, 7) and Hydrogen round 12 item 4 (`collab/core-v3/NEW-CORES-R12.md`).

## Purpose
Models the public payroll as headcounts in six cadres (teachers, police, health, revenue, PWD, clerical), each split by five community groups, so that the public wage bill, public-administration employment and the education and health staffing follow sanctioned posts, vacancies, hiring under the reservation rules, and attrition. It replaces the single `pub.emp_growth` growth path for the public wage bill when on.

## State it keeps
| Item | Shape / unit | Meaning |
|---|---|---|
| `hist["payroll"]["E"]` | 6 x 5, persons | staff in post by cadre and group |
| `hist["payroll"]["S"]` | 6 vector, persons | sanctioned posts, refreshed each April |
| `hist["payroll"]["norm"]`, `drv0` | 6 x driver, posts per driver unit | sanction norms back-solved at month 1 and the driver values then |
| `hist["payroll"]["U"]` | 6 x 5, persons | unfilled reserved backlog (NCA) by cadre and group |
| `hist["payroll"]["pen"]` | scalar, persons | pensioner stock (published; pension cash held) |
| `hist["payroll"]["stair"]` | index | DA stair, updated January and July only |
| `hist["payroll"]["cum_hire"]`, `cum_attr` | persons | cumulative hires and attrition by cadre |
| `cal["W_pub0"]` (state.cal) | Rs lakh a month | cutover public wage bill (fiscal) |
| `w0` (object) | Rs lakh a month per head, 6 vector | cutover pay per head by cadre |
| `idx_base` (object) | persons | cutover total staff, for the employment index |

## Model
- **Sanction norm x driver** (ad hoc rule): S_c = norm_c x driver_c, with the norm back-solved so that S0 = E0 / (1 - vac0) at month 1. Clerical posts are a ratio to the other five cadres' posts (`_sanction`).
- **Vacancy-filling matching** (ad hoc rule): hires H_c = min(lambda_psc x V_c, room_c), with V_c = max(S_c - E_c, 0): a fixed monthly share of vacancies is filled (the Public Service Commission rate).
- **Budget envelope** (ad hoc rule): the room is the cadre's share of an envelope that grows with the old path's volume growth and the real output index.
- **Headcount stock-flow ledger**: E' = E - attrition + hires, with attrition proportional to the stock; the same stock feeds the bill and the pensioner stock.
- **Reservation quota with backlog** (rule from Kerala State and Subordinate Services Rules 1958, as coded): reserved block Hc x sum(omega), plus up to a quarter of the group's backlog, capped by the qualified pool; the open block is split by qualified pool x merit.
- **Half-yearly DA stair** (ad hoc rule): the pay index is read only in January and July, so there is no monthly DA-deficit spiral.

## How it works (each month; yearly steps marked)
1. **April (yearly): sanction refresh.** `_sanction(first=False)`: drivers d = [enrolment, population, beds + phc_beds x PHCs, population / 5.2, road km (or population), 0]; S = norm x d; S_clerical = norm_clerical x sum(S of the other five).
2. **January and July (half-yearly): DA stair.** stair = `pay_idx` (state.hist), which fiscal builds monthly as pay_idx *= exp(pub.pay_index x pi + pub.pay_real / 12).
3. **Vacancies.** V_c = max(S_c - E_c, 0), with E_c = sum over groups of E[c, g].
4. **Envelope and room.** env = (1 + pub.emp_growth)^(n/12) x gdp_ridx^(payroll.env_elast). Attrition A = (payroll.ret + payroll.quit)/12 x E. room_c = max(0, E0_c x env - (E_c - sum_g A[c, g])). (The first assignment of `room` at line 85 is overwritten at line 89 and is dead code.)
5. **Hiring.** H_c = min(payroll.lambda_psc x V_c, room_c) x (1 - payroll.hiring_freeze).
6. **Pensioners.** pen <- pen x (1 - pen_mort/12) + sum_g ret/12 x E.
7. **Reservation and merit, by cadre c** (only if H_c > 0), with omega_g = payroll.reservation[g], q_res = sum omega, qual normalised, mer = payroll.merit:
   - open block: hm_g = H_c (1 - q_res) (qual_g mer_g) / sum(qual mer);
   - reserved target: tgt_g = H_c omega_g + min(U_cg, 0.25 H_c omega_g);
   - pool cap: cap_g = qual_g H_c payroll.qual_cap;
   - delivered: hr_g = min(tgt_g, max(cap_g - hm_g, 0)) (zero if q_res = 0);
   - backlog: U_cg <- max(U_cg + H_c omega_g - hr_g, 0);
   - hires by group: new_g = hm_g + hr_g; any shortfall miss = H_c - sum new is hired from the open pool by qual_g.
8. **Stock update.** E <- max(E - A + new, 0). Cumulative hires and attrition are updated.
9. **Pay bill.** bill_c = E_c' x w0_c x stair x payroll.pay_commission_mult; W_pub = sum_c bill_c; written to `m["W_pub"]`.
10. **Employment index.** idx = sum E' / idx_base; production's public-administration employment follows this in place of (1 + pub.emp_growth)^(n/12).
11. **Read-back.** m["education"]["ptr_payroll"] = enrolment / teachers (cadre 0); m["health"]["payroll_staff"] = cadre 2 staff. The education and health cores keep their own stocks for quality indicators (held).
12. **Published only.** `m["payroll"]`: E, E_g, S, V, vacancy rate, hires, attrition, room, bill, W_pub, idx, pensioners, nca (backlog), group shares, stair, and `pen_bill_held` = pen x pen_ratio x mean(w0) x stair (not paid; held).

## Inputs
| From | What (sim.m key, state field or lever) |
|---|---|
| state.cal | `W_pub0` (fiscal cutover wage bill) |
| state.hist | `pay_idx` (DA stair, fiscal), `gdp_ridx` (real output index, fiscal) |
| m["education"] | `enrol` (driver for teachers) |
| m["health"] | `beds`, `phc` (driver for health posts) |
| sim.infra | `roads` (driver for PWD; used only when `infra.on` > 0) |
| sim.state.cells | `persons` (population driver) |
| levers | all `payroll.*` and `pub.emp_growth`, `pub.pay_index`, `pub.pay_real` (via fiscal), `infra.on` |

## Outputs
| To | What (sim.m key, ledger post, state field) |
|---|---|
| fiscal (via `m["W_pub"]`) | public wage bill, replacing the pub.emp_growth path when on |
| production | public-administration employment index (`m["payroll"]["idx"]`, in place of the growth path) |
| education core | `m["education"]["ptr_payroll"]` |
| health core | `m["health"]["payroll_staff"]` |
| sim.m | `m["payroll"]` (published detail), `m["payroll_on"]` |
| state.hist | `payroll` (E, U, pen, S, norm, stair, cumulative flows) |
| ledger | none directly; the wage bill enters through fiscal's `W_pub` (held: pension cash in `transfers`) |

## Levers
| Lever | Default | Unit | Tier | Note (short) |
|---|---|---|---|---|
| `payroll.lambda_psc` | 0.036 | a month | calibration | share of vacancies filled a month; set so hiring equals attrition at the cutover vacancy rate |
| `payroll.hiring_freeze` | 0.0 | 0/1 | policy | 1 stops hiring (dated lever) |
| `payroll.env_elast` | 1.0 | x | policy | elasticity of the envelope to real output (GUESS 1.0) |
| `payroll.pay_commission_mult` | 1.0 | x | policy | dated Pay Commission step on base pay (Neon suggests 1.15 in 1966, 1.25 in 1973; not canon) |
| `payroll.reservation` | General 0, Ezhava 0.14, Muslim 0.10, LC_OBC and SC_ST (values not read in full; see lever file) | share | policy | reserved share of direct recruitment by group (Rules 1958, Hydrogen item 4) |
| `payroll.merit` | [1, 1, 1, 1, 1] | x | calibration | merit weight in open competition |
| `payroll.qual` | [0.40, 0.25, 0.10, 0.15, 0.10] | share | calibration | qualified-pool shares by group (GUESS from 1961 gaps) |
| `payroll.qual_cap` | 1.6 | x | calibration | pool can supply this multiple of its qualified share (GUESS) |
| `payroll.ret` | 0.025 | a year | calibration | retirement rate (GUESS, 40-year service) |
| `payroll.quit` | 0.005 | a year | calibration | quit rate (GUESS) |
| `payroll.pen_mort` | 0.05 | a year | calibration | pensioner mortality (GUESS) |
| `payroll.pen_ratio` | 0.5 | share | calibration | pension as share of pay (published only; held) |
| `payroll.phc_beds` | 8.0 | beds | calibration | bed-equivalents per PHC in the health driver (GUESS) |
| `payroll.vac0` | 0.065 | share | calibration | cutover vacancy rate, 5 to 8 percent band (Neon review point 7) |
| `payroll.staff0` | [136700, 12500, 33000, 23600, 33000, 37800] | persons | calibration | cutover staff by cadre (teachers from the education seed) |
| `payroll.share0` | [0.585, 0.19, 0.075, 0.095, 0.055] | share | calibration | community shares of staff at cutover (Nettur Commission 1968-70) |
| `payroll.pay_share` | [0.597, 0.045, 0.132, 0.07, 0.07, 0.086] | share | calibration | cadre shares of the cutover wage bill |
| `pub.emp_growth` | 0.01 | a year | policy | public employment volume growth (the envelope; also the off path) |
| `infra.on` | 1 | switch | policy | when 1, the PWD driver uses the road stock (V3-104) |

Dated changes: none recorded in the facts sheet.

## Calibration and data
- Cutover staff `payroll.staff0` and community shares `payroll.share0` are taken from the 1961 seeds; teachers equal the education core's seed (all managements); the community split follows the Nettur Commission 1968-70 figures (as cited in the lever note).
- Cutover wage bill `W_pub0` comes from fiscal (`wage:public|`), split by `pay_share`.
- GUESS values: `env_elast`, `qual`, `qual_cap`, `ret`, `quit`, `pen_mort`, `phc_beds`, and `vac0` (band from Neon review point 7).
- Calibration fixes the sanction norms so month 1 has no hiring jump.

## Tests
`sim/tests/test_core_v3_payroll.py` (10 tests):
- `test_off_is_the_old_path`: switch off reproduces the pub.emp_growth path.
- `test_cutover_is_neutral`: month 1 bill and employment equal the old path.
- `test_staff_never_exceed_sanction_and_vacancies_nonnegative`.
- `test_vacancy_band_and_wage_bill_share`.
- `test_da_moves_half_yearly`.
- `test_reservation_raises_sc_st_share_slowly`.
- `test_hiring_freeze_stops_hiring`.
- `test_carve_out_replaces_the_public_employment_growth`.
- `test_pay_commission_step_raises_the_bill`.
- `test_ledger_balances_every_month`.

## Known faults, held items and policy decisions
- Bug (minor, dead code): line 85 computes `room` without attrition and is overwritten at line 89 (dead code; no output effect). Tidy only.
- Held: pension cash stays in fiscal `transfers`; `pen_bill_held` is published only.
- Held: the education and health cores keep their own staffing stocks for quality indicators; payroll only reads back `ptr_payroll` and `payroll_staff`.
- Held: docstring says the DA stair comes from `pub.pay_index`; in code it is `pay_idx` in state.hist, which fiscal builds from `pub.pay_index` and `pub.pay_real`. Same path, different key name.
- Policy decision: `payroll.pay_commission_mult` = 1.0 (no Pay Commission step); the 1966 and 1973 steps are Neon suggestions, not canon.
- Policy decision: reservation shares follow the 1958 Rules as coded; the quota pool shares (`payroll.qual`) and `qual_cap` are GUESS calibration.
