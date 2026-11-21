# Review findings: world-1960-01_1960-12-steer-s1960

Mechanical findings only (framework review T6). Claude reads them and does the judgement items; nothing here decides.

## 1. Names of the dead in later events (0)

None.

## 2. December to January level jumps (22)

Against world-1959-01_1959-12-steer-s1959 1959-12 against 1960-01. Limits: `jump` rule in params/checks.yaml.

| column | from | to | change | limit |
|---|---|---|---|---|
| rain_mm | 1959-12: 34 | 1960-01: 9.4 | 72% | 50% |
| rice_stock_months | 1959-12: 2.53 | 1960-01: 3.94 | 56% | 50% |
| rice_imports_t | 1959-12: 21926 | 1960-01: 60000 | 174% | 50% |
| rice_open_market_premium | 1959-12: 0.011 | 1960-01: 0.03 | 173% | 50% |
| ration_margin_lakh | 1959-12: 26.7757 | 1960-01: 0 | 100% | 50% |
| fp_births_averted | 1959-12: 11875 | 1960-01: 27325 | 130% | 50% |
| fp_sterilised_stock | 1959-12: 96800 | 1960-01: 159056 | 64% | 50% |
| dev_account_edu_health_lakh | 1959-12: 2 | 1960-01: 5.4 | 170% | 50% |
| inv_public_lakh | 1959-12: 25.287 | 1960-01: 144.386 | 471% | 50% |
| hh_deprivation_max | 1959-12: 0.0427 | 1960-01: 0.0673 | 58% | 50% |
| leg_sittings | 1959-12: 8 | 1960-01: 0 | 100% | 50% |
| leg_acts | 1959-12: 11 | 1960-01: 0 | 100% | 50% |
| leg_adjournment_notices | 1959-12: 3 | 1960-01: 0 | 100% | 50% |
| leg_questions_notices | 1959-12: 741 | 1960-01: 0 | 100% | 50% |
| leg_questions_oral | 1959-12: 54 | 1960-01: 0 | 100% | 50% |
| leg_calling_attention | 1959-12: 5 | 1960-01: 0 | 100% | 50% |
| leg_pmb_introduced | 1959-12: 2 | 1960-01: 0 | 100% | 50% |
| leg_resolutions | 1959-12: 1 | 1960-01: 0 | 100% | 50% |
| ledger_gov_net_lending_lakh | 1959-12: -18.47 | 1960-01: -186.04 | 907% | 50% |
| acc_trade_balance_lakh | 1959-12: -116.47 | 1960-01: -338.02 | 190% | 50% |
| acc_current_account_lakh | 1959-12: -22.22 | 1960-01: -237.84 | 970% | 50% |
| acc_gov_net_lending_lakh | 1959-12: -18.47 | 1960-01: -186.04 | 907% | 50% |

## 3. Constant or empty indicator columns (of 249; 14 listed in flat_ok)

- empty all year: 0 []
- constant, but different from the previous December (annual-looking): 19 ['ration_margin_lakh', 'fp_clinics', 'fp_acceptors', 'fp_births_averted', 'fp_sterilised_stock', 'actors_named_workers', 'actors_residual_min', 'politics_roll_adults_m', 'politics_roll_before_m', 'lb_bodies_panchayat', 'lb_bodies_municipality', 'lb_bodies_corporation', 'lb_pop_town_m', 'lb_pop_city_m', 'lb_adults_m', 'lb_members_scst_share', 'lb_members_women', 'lb_reserved_scst', 'lb_reserved_women']
- constant and equal to the previous December (monthly and flat, Claude to sort): 52 ['acts_bodies', 'acts_waiting_builds', 'gov_bills_in', 'gov_acts_passed', 'gov_forks', 'gov_in_force', 'w1e_acres_sold', 'w1e_proceeds_lakh', 'pfc_drawn_lakh', 'disasters_flood', 'disasters_landslides', 'agri_food_stress', 'inr_per_krs', 'usd_per_krs', 'krs_par_usd_cents', 'rbk_reserves_inr_share', 'rbk_reserves_gbp_share', 'rbk_reserves_usd_share', 'rbk_fx_valuation_crore', 'firms_entries', 'xc_takeup', 'exch_crash', 'export_row_coconut_oil_lakh', 'export_row_copra_lakh', 'export_row_fish_lakh', 'export_row_coconut_other_lakh', 'power_supply_mw', 'power_factor', 'dev_cdr_cut_per_1000', 'dev_external_secured_lakh', 'dev_reimbursed_lakh', 'power_thermal_mw', 'coal_imports_t', 'coal_cost_lakh', 'cap_roads', 'payroll_da_pct', 'org_campaigns', 'hh_check_1', 'hh_check_2', 'hh_check_3', 'hh_kappa', 'identity_fired', 'mov_tamil_taluk_demand', 'mov_canara_sup', 'mov_canara_demand', 'bust_distress', 'charisma_cpk', 'leg_ordinances_lapsed', 'leg_adjournment_admitted', 'leg_disorder', 'leg_suspensions', 'acc_bop_residual_lakh']

## 4. Indicators outside the kickoff 5th to 95th band (15 columns)

kickoff-1960-s1960: 30 seeds, 5th to 95th percentile by month.

| column | months_outside | first | value | band |
|---|---|---|---|---|
| acts_on_register | 10 | 1960-03 | 8 | 7 to 7 |
| dev_account_edu_health_lakh | 2 | 1960-11 | 20.2 | 19.7 to 20.055 |
| dev_account_industry_jv_lakh | 5 | 1960-08 | 118.3 | -153.455 to -126.195 |
| dev_spent_lakh | 1 | 1960-07 | 33.1 | 33.325 to 42.93 |
| exch_index | 2 | 1960-06 | 225.84 | 180.212 to 224.58 |
| export_row_cashew_lakh | 1 | 1960-12 | 151.6 | 150.301 to 150.54 |
| export_row_coir_lakh | 1 | 1960-12 | 139.715 | 138.519 to 138.739 |
| firms_light_entries | 2 | 1960-06 | 20 | 23 to 50.1 |
| fund_transfer_lakh | 2 | 1960-11 | 1.6 | 1.4 to 1.49 |
| leg_acts_major | 1 | 1960-02 | 1 | 0 to 0 |
| leg_cut_motions | 1 | 1960-07 | 146 | 178.55 to 299.35 |
| leg_divisions | 1 | 1960-02 | 17 | 5.45 to 16.55 |
| leg_ordinances | 2 | 1960-05 | 3 | 0 to 2.55 |
| leg_pmb_introduced | 1 | 1960-11 | 3 | 0 to 2.55 |
| windfall_duty_lakh | 2 | 1960-11 | 2.28 | 2 to 2.13 |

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
| exports_row_crore | Exports to the rest of the world | 65.827 | [45.0, 61.0] | above |
