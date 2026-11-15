# Review findings: world-1958-01_1958-12-steer-s1958

Mechanical findings only (framework review T6). Claude reads them and does the judgement items; nothing here decides.

## 1. Names of the dead in later events (0)

None.

## 2. December to January level jumps (21)

Against world-1957-01_1957-12-steer-s1957 1957-12 against 1958-01. Limits: `jump` rule in params/checks.yaml.

| column | from | to | change | limit |
|---|---|---|---|---|
| rain_mm | 1957-12: 28.9 | 1958-01: 4.4 | 85% | 50% |
| rain_pct_normal | 1957-12: 60 | 1958-01: 26 | 57% | 50% |
| rice_imports_t | 1957-12: 37018 | 1958-01: 60000 | 62% | 50% |
| rice_open_market_premium | 1957-12: 0.019 | 1958-01: 0.031 | 63% | 50% |
| ration_subsidy_lakh | 1957-12: 14.3677 | 1958-01: 0.188592 | 99% | 50% |
| fp_clinics | 1957-12: 20 | 1958-01: 60 | 200% | 50% |
| fp_acceptors | 1957-12: 5000 | 1958-01: 55000 | 1000% | 50% |
| windfall_duty_lakh | 1957-12: 0.25 | 1958-01: 0.9 | 260% | 50% |
| fund_transfer_lakh | 1957-12: 0.18 | 1958-01: 0.63 | 250% | 50% |
| hazards_fired | 1957-12: 1 | 1958-01: 0 | 100% | 50% |
| leg_sittings | 1957-12: 5 | 1958-01: 0 | 100% | 50% |
| leg_acts | 1957-12: 3 | 1958-01: 0 | 100% | 50% |
| leg_walkouts | 1957-12: 1 | 1958-01: 0 | 100% | 50% |
| leg_adjournment_notices | 1957-12: 7 | 1958-01: 0 | 100% | 50% |
| leg_questions_notices | 1957-12: 371 | 1958-01: 0 | 100% | 50% |
| leg_questions_oral | 1957-12: 47 | 1958-01: 0 | 100% | 50% |
| leg_calling_attention | 1957-12: 3 | 1958-01: 0 | 100% | 50% |
| leg_pmb_introduced | 1957-12: 2 | 1958-01: 0 | 100% | 50% |
| leg_resolutions | 1957-12: 1 | 1958-01: 0 | 100% | 50% |
| acc_trade_balance_lakh | 1957-12: -163.35 | 1958-01: -286.28 | 75% | 50% |
| acc_current_account_lakh | 1957-12: -76.73 | 1958-01: -190.64 | 148% | 50% |

## 3. Constant or empty indicator columns (of 230; 14 listed in flat_ok)

- empty all year: 0 []
- constant, but different from the previous December (annual-looking): 8 ['fp_clinics', 'fp_acceptors', 'fp_births_averted', 'fp_sterilised_stock', 'actors_residual_min', 'mov_canara_sup', 'politics_roll_adults_m', 'politics_roll_before_m']
- constant and equal to the previous December (monthly and flat, Claude to sort): 52 ['gov_adopted', 'gov_bills_in', 'gov_acts_passed', 'gov_forks', 'gov_in_force', 'foreign_leverage_india', 'disasters_flood', 'disasters_landslides', 'agri_food_stress', 'inr_per_krs', 'usd_per_krs', 'krs_par_usd_cents', 'rbk_reserves_inr_share', 'rbk_reserves_gbp_share', 'rbk_reserves_usd_share', 'rbk_fx_valuation_crore', 'xc_takeup', 'exch_crash', 'export_row_coconut_oil_lakh', 'export_row_copra_lakh', 'export_row_fish_lakh', 'export_row_coconut_other_lakh', 'dev_account_edu_health_lakh', 'dev_running_cost_lakh', 'power_supply_mw', 'power_factor', 'dev_cdr_cut_per_1000', 'dev_external_secured_lakh', 'dev_reimbursed_lakh', 'power_thermal_mw', 'coal_imports_t', 'coal_cost_lakh', 'works_output_lakh', 'works_jobs', 'skills_stock', 'skills_tfp_pct', 'rubber_kept_t', 'cotton_imports_t', 'cotton_cost_lakh', 'org_campaigns', 'hh_check_1', 'hh_check_2', 'hh_check_3', 'hh_kappa', 'identity_fired', 'mov_tamil_taluk_demand', 'mov_canara_demand', 'boom_gap', 'bust_distress', 'charisma_cpk', 'leg_adjournment_admitted', 'acc_bop_residual_lakh']

## 4. Indicators outside the kickoff 5th to 95th band (31 columns)

kickoff-1958-s1958: 30 seeds, 5th to 95th percentile by month.

| column | months_outside | first | value | band |
|---|---|---|---|---|
| acc_hh_balance_lakh | 5 | 1958-01 | 96.37 | 95.13 to 95.17 |
| bank_failures | 2 | 1958-02 | 2 | 0 to 1 |
| cpk_line | 6 | 1958-02 | 0.265 | 0.22625 to 0.2611 |
| dev_plant_strikes | 1 | 1958-06 | 1 | 0 to 0 |
| exch_cap_lakh | 6 | 1958-07 | 5012.5 | 2832.84 to 4812.43 |
| exch_index | 3 | 1958-09 | 188.35 | 103.848 to 183.046 |
| firms_light_entries | 1 | 1958-03 | 57 | 20.45 to 52.75 |
| health_epidemic_deaths | 1 | 1958-10 | 20.5 | 0 to 16.585 |
| hh_deprivation_max | 6 | 1958-01 | 0.0734 | 0.074 to 0.074 |
| hh_deprivation_wl | 10 | 1958-01 | 0.01256 | 0.01275 to 0.01277 |
| hh_deprived_k | 2 | 1958-01 | 2494.18 | 2507.65 to 2508.11 |
| hh_deprived_pct | 2 | 1958-01 | 11.87 | 11.9345 to 11.937 |
| hh_money_drift_lakh | 10 | 1958-03 | 39.151 | 27.304 to 33.8395 |
| hh_saving_lakh | 5 | 1958-01 | 92.754 | 90.9491 to 92.251 |
| hh_unmet_lakh | 6 | 1958-01 | 25.532 | 25.7385 to 25.743 |
| inv_total_lakh | 1 | 1958-03 | 456.111 | 425.57 to 453.796 |
| leg_acts | 1 | 1958-02 | 5 | 0 to 3 |
| leg_acts_major | 2 | 1958-08 | 2 | 1 to 1.55 |
| leg_amendments_adopted | 1 | 1958-08 | 16 | 0 to 9.55 |
| leg_amendments_moved | 3 | 1958-07 | 64 | 0 to 38.65 |
| leg_bills_introduced | 2 | 1958-07 | 2 | 0 to 1 |
| leg_bills_passed_assembly | 3 | 1958-07 | 3 | 0 to 2 |
| leg_calling_attention | 2 | 1958-08 | 0 | 1 to 16 |
| leg_divisions | 1 | 1958-07 | 43 | 31 to 41.55 |
| leg_pmb_introduced | 1 | 1958-02 | 4 | 0 to 3 |
| leg_questions_notices | 2 | 1958-07 | 1636 | 1120.5 to 1572.65 |
| leg_questions_oral | 2 | 1958-07 | 187 | 122.9 to 176 |
| leg_resolutions | 1 | 1958-08 | 0 | 1 to 2 |
| leg_sittings | 2 | 1958-07 | 21 | 15 to 20 |
| leg_suspensions | 1 | 1958-07 | 2 | 0 to 1 |
| windfall_duty_lakh | 1 | 1958-05 | 1.38 | 1.37 to 1.37 |

## 5. Menu outcomes whose fact is missing from effects.facts (0)

54 fact effects checked over 106 outcomes (0 without a menu file entry, e.g. templated) (A-NG6).

None.

## 6. Fallbacks that fired

Not built: waits for R4 (fallback log).

## 7. Hidden items in public records

Not built: waits for X7.

## 8. Coupling counts

Not built: waits for X2 (`world check --coupling` exists separately).

## 9. Anchors outside their band (0)

Real Kerala figures in params/targets_1950s.yaml (D16 phase 7 A); `world targets RUN` prints the whole table. Guides are never findings.

None.
