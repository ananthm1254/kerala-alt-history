# Review findings: world-1959-01_1959-12-steer-s1959

Mechanical findings only (framework review T6). Claude reads them and does the judgement items; nothing here decides.

## 1. Names of the dead in later events (0)

None.

## 2. December to January level jumps (14)

Against world-1958-01_1958-12-steer-s1958 1958-12 against 1959-01. Limits: `jump` rule in params/checks.yaml.

| column | from | to | change | limit |
|---|---|---|---|---|
| rain_mm | 1958-12: 7.7 | 1959-01: 3 | 61% | 50% |
| ration_margin_lakh | 1958-12: 6.45916 | 1959-01: 0 | 100% | 50% |
| health_epidemic_deaths | 1958-12: 1 | 1959-01: 0.3 | 70% | 50% |
| fp_clinics | 1958-12: 60 | 1959-01: 100 | 67% | 50% |
| fp_acceptors | 1958-12: 55000 | 1959-01: 85000 | 55% | 50% |
| fp_births_averted | 1958-12: 625 | 1959-01: 11875 | 1800% | 50% |
| fp_sterilised_stock | 1958-12: 40000 | 1959-01: 96800 | 142% | 50% |
| firms_light_entries | 1958-12: 43 | 1959-01: 65 | 51% | 50% |
| windfall_duty_lakh | 1958-12: 0.31 | 1959-01: 0.58 | 87% | 50% |
| fund_release_lakh | 1958-12: 2.69 | 1959-01: 1.28 | 52% | 50% |
| fund_transfer_lakh | 1958-12: 0.22 | 1959-01: 0.41 | 86% | 50% |
| leg_acts | 1958-12: 12 | 1959-01: 0 | 100% | 50% |
| acc_trade_balance_lakh | 1958-12: -203.04 | 1959-01: -326.33 | 61% | 50% |
| acc_current_account_lakh | 1958-12: -114.71 | 1959-01: -227.61 | 98% | 50% |

## 3. Constant or empty indicator columns (of 244; 14 listed in flat_ok)

- empty all year: 0 []
- constant, but different from the previous December (annual-looking): 14 ['fp_clinics', 'fp_acceptors', 'fp_births_averted', 'fp_sterilised_stock', 'actors_named_workers', 'actors_residual_min', 'politics_roll_adults_m', 'politics_roll_before_m', 'lb_bodies_panchayat', 'lb_bodies_municipality', 'lb_bodies_corporation', 'lb_pop_town_m', 'lb_pop_city_m', 'lb_adults_m']
- constant and equal to the previous December (monthly and flat, Claude to sort): 48 ['acts_bodies', 'acts_waiting_builds', 'gov_bills_in', 'gov_acts_passed', 'gov_forks', 'disasters_landslides', 'agri_food_stress', 'inr_per_krs', 'usd_per_krs', 'krs_par_usd_cents', 'rbk_reserves_inr_share', 'rbk_reserves_gbp_share', 'rbk_reserves_usd_share', 'rbk_fx_valuation_crore', 'firms_entries', 'xc_takeup', 'exch_crash', 'export_row_coconut_oil_lakh', 'export_row_copra_lakh', 'export_row_fish_lakh', 'export_row_coconut_other_lakh', 'power_supply_mw', 'power_factor', 'dev_cdr_cut_per_1000', 'dev_external_secured_lakh', 'dev_reimbursed_lakh', 'dev_plant_strikes', 'power_thermal_mw', 'coal_imports_t', 'coal_cost_lakh', 'cotton_imports_t', 'cotton_cost_lakh', 'cap_roads', 'payroll_da_pct', 'org_campaigns', 'hh_check_1', 'hh_check_2', 'hh_check_3', 'hh_kappa', 'identity_fired', 'mov_tamil_taluk_demand', 'mov_canara_demand', 'boom_gap', 'bust_distress', 'charisma_cpk', 'leg_adjournment_admitted', 'leg_no_confidence', 'acc_bop_residual_lakh']

## 4. Indicators outside the kickoff 5th to 95th band (16 columns)

kickoff-1959-s1959: 30 seeds, 5th to 95th percentile by month.

| column | months_outside | first | value | band |
|---|---|---|---|---|
| acc_current_account_lakh | 4 | 1959-01 | -227.61 | -225.162 to -218.499 |
| acc_gov_net_lending_lakh | 1 | 1959-12 | -18.47 | -18.31 to -17.326 |
| acc_hh_balance_lakh | 1 | 1959-06 | 6.57 | 5.684 to 6.442 |
| acc_trade_balance_lakh | 4 | 1959-01 | -326.33 | -323.882 to -317.219 |
| actors_residual_min | 5 | 1959-08 | 16865.5 | 17139.5 to 26407.2 |
| acts_on_register | 7 | 1959-05 | 5 | 3 to 4 |
| firms_light_entries | 2 | 1959-01 | 65 | 40.45 to 62 |
| firms_light_jobs | 1 | 1959-04 | 71760 | 70090.5 to 71356.5 |
| firms_light_units | 1 | 1959-04 | 2392 | 2336.35 to 2378.55 |
| gov_adopted | 1 | 1959-03 | 3 | 1 to 2 |
| health_epidemic_deaths | 1 | 1959-02 | 1.5 | 0 to 1.14 |
| inv_posted_new_lakh | 1 | 1959-01 | 365.261 | 353.176 to 362.021 |
| inv_total_lakh | 1 | 1959-01 | 521.36 | 501.218 to 515.959 |
| ledger_gov_net_lending_lakh | 1 | 1959-12 | -18.47 | -18.31 to -17.326 |
| leg_bills_passed_assembly | 2 | 1959-02 | 3 | 5 to 11.55 |
| leg_ordinances_lapsed | 1 | 1959-08 | 4 | 0 to 2.55 |

## 5. Menu outcomes whose fact is missing from effects.facts (0)

54 fact effects checked over 106 outcomes (0 without a menu file entry, e.g. templated) (A-NG6).

None.

## 6. Fallbacks that fired

Not built: waits for R4 (fallback log).

## 7. Hidden items in public records

Not built: waits for X7.

## 8. Coupling counts

Not built: waits for X2 (`world check --coupling` exists separately).

## 9. Anchors outside their band (1)

Real Kerala figures in params/targets_1950s.yaml (D16 phase 7 A); `world targets RUN` prints the whole table. Guides are never findings.

| id | indicator | sim | band | verdict |
|---|---|---|---|---|
| exports_row_crore | Exports to the rest of the world | 61.987 | [45.0, 61.0] | above |
