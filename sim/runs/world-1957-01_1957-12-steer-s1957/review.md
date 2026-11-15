# Review findings: world-1957-01_1957-12-steer-s1957

Mechanical findings only (framework review T6). Claude reads them and does the judgement items; nothing here decides.

## 1. Names of the dead in later events (0)

None.

## 2. December to January level jumps (16)

Against world-1956-01_1956-12-steer-s1956 1956-12 against 1957-01. Limits: `jump` rule in params/checks.yaml.

| column | from | to | change | limit |
|---|---|---|---|---|
| rain_mm | 1956-12: 9.1 | 1957-01: 1.2 | 87% | 50% |
| rain_pct_normal | 1956-12: 19 | 1957-01: 7 | 63% | 50% |
| gov_adopted | 1956-12: 2 | 1957-01: 0 | 100% | 50% |
| rice_stock_months | 1956-12: 2.48 | 1957-01: 4.02 | 62% | 50% |
| rice_imports_t | 1956-12: 9955 | 1957-01: 60000 | 503% | 50% |
| rice_open_market_premium | 1956-12: 0.005 | 1957-01: 0.032 | 540% | 50% |
| ration_margin_lakh | 1956-12: 4.97884 | 1957-01: 0 | 100% | 50% |
| firms_spend_lakh | 1956-12: 6.5833 | 1957-01: 13.8333 | 110% | 50% |
| firms_light_entries | 1956-12: 21 | 1957-01: 35 | 67% | 50% |
| fund_release_lakh | 1956-12: 1.72 | 1957-01: 3.73 | 117% | 50% |
| leg_acts | 1956-12: 1 | 1957-01: 0 | 100% | 50% |
| leg_ordinances_lapsed | 1956-12: 2 | 1957-01: 0 | 100% | 50% |
| ledger_gov_net_lending_lakh | 1956-12: -21.84 | 1957-01: -87.72 | 302% | 50% |
| acc_trade_balance_lakh | 1956-12: -24.52 | 1957-01: -302.23 | 1133% | 50% |
| acc_current_account_lakh | 1956-12: 53.26 | 1957-01: -208.01 | 491% | 50% |
| acc_gov_net_lending_lakh | 1956-12: -21.84 | 1957-01: -87.72 | 302% | 50% |

## 3. Constant or empty indicator columns (of 232; 14 listed in flat_ok)

- empty all year: 0 []
- constant, but different from the previous December (annual-looking): 7 ['actors_residual_min', 'hh_kappa', 'politics_reshare_kerala_socialist_party_before', 'politics_reshare_kerala_socialist_party_after', 'politics_roll_adults_m', 'politics_roll_before_m', 'leg_ordinances_lapsed']
- constant and equal to the previous December (monthly and flat, Claude to sort): 52 ['foreign_leverage_india', 'nl_pepper_t_year', 'nl_cardamom_t_year', 'disasters_flood', 'disasters_landslides', 'agri_food_stress', 'health_epidemic_deaths', 'fp_clinics', 'fp_acceptors', 'fp_births_averted', 'fp_sterilised_stock', 'inr_per_krs', 'usd_per_krs', 'krs_par_usd_cents', 'rbk_reserves_inr_share', 'rbk_reserves_gbp_share', 'rbk_reserves_usd_share', 'rbk_fx_valuation_crore', 'xc_takeup', 'exch_crash', 'export_row_coconut_oil_lakh', 'export_row_copra_lakh', 'export_row_fish_lakh', 'export_row_coconut_other_lakh', 'dev_running_cost_lakh', 'power_supply_mw', 'power_factor', 'dev_cdr_cut_per_1000', 'dev_reimbursed_lakh', 'dev_plant_strikes', 'power_thermal_mw', 'coal_imports_t', 'coal_cost_lakh', 'works_output_lakh', 'works_jobs', 'skills_stock', 'skills_tfp_pct', 'rubber_kept_t', 'cotton_imports_t', 'cotton_cost_lakh', 'org_campaigns', 'hh_check_1', 'hh_check_2', 'hh_check_3', 'identity_fired', 'mov_tamil_taluk_demand', 'mov_canara_demand', 'boom_gap', 'bust_distress', 'charisma_cpk', 'leg_adjournment_admitted', 'acc_bop_residual_lakh']

## 4. Indicators outside the kickoff 5th to 95th band (62 columns)

kickoff-1957-s1957: 30 seeds, 5th to 95th percentile by month.

| column | months_outside | first | value | band |
|---|---|---|---|---|
| acc_gov_net_lending_lakh | 6 | 1957-07 | -120.57 | -115.727 to -114.919 |
| acc_hh_balance_lakh | 9 | 1957-01 | 165.95 | 191.905 to 191.94 |
| bank_failures | 2 | 1957-05 | 2 | 0 to 1.55 |
| covert_ussr_lakh | 5 | 1957-05 | 9.35 | 9.29 to 9.3 |
| demog_cbr_ann | 12 | 1957-01 | 39.12 | 42.6 to 42.6 |
| dev_account_edu_health_lakh | 5 | 1957-08 | 17.4 | 20.3 to 20.3 |
| dev_account_industry_jv_lakh | 6 | 1957-07 | -125.7 | -116.2 to -116.2 |
| dev_external_secured_lakh | 2 | 1957-09 | 158.3 | 0 to 0 |
| dev_projects_open | 5 | 1957-08 | 20 | 19 to 19 |
| dev_spent_lakh | 6 | 1957-07 | 23.7 | 14.2 to 14.2 |
| econ_growth_per_head | 1 | 1957-12 | 0.0118386 | 0.00963034 to 0.0111393 |
| export_row_mineral_sands_lakh | 1 | 1957-12 | 18.247 | 17.9384 to 18.1355 |
| export_row_timber_lakh | 1 | 1957-12 | 1.288 | 1.266 to 1.2801 |
| export_row_traditional_mfg_lakh | 2 | 1957-11 | 6.691 | 6.5569 to 6.5912 |
| gov_acts_passed | 1 | 1957-07 | 1 | 0 to 0.55 |
| gov_adopted | 1 | 1957-07 | 2 | 0 to 0 |
| gov_forks | 1 | 1957-07 | 1 | 0 to 0 |
| gov_in_force | 6 | 1957-07 | 93 | 89 to 91 |
| hazards_fired | 1 | 1957-12 | 1 | 0 to 0 |
| hh_deprivation_max | 11 | 1957-02 | 0.0364 | 0.0367 to 0.036755 |
| hh_deprivation_wl | 11 | 1957-02 | 0.00915 | 0.0092 to 0.0092465 |
| hh_deprived_k | 8 | 1957-05 | 3904.34 | 3925.6 to 3935.82 |
| hh_deprived_pct | 6 | 1957-07 | 15.194 | 15.2752 to 15.3186 |
| hh_money_drift_lakh | 2 | 1957-11 | 24.279 | 8.06295 to 21.7308 |
| hh_poverty_pct | 1 | 1957-12 | 44.675 | 44.9382 to 45.1146 |
| hh_saving_lakh | 8 | 1957-01 | 163.997 | 189.44 to 190.781 |
| hh_unmet_lakh | 8 | 1957-02 | 23.78 | 23.308 to 23.347 |
| intention_cpk | 12 | 1957-01 | 0.294 | 0.24 to 0.254 |
| intention_ksc | 12 | 1957-01 | 0.353 | 0.282 to 0.28755 |
| inv_posted_new_lakh | 2 | 1957-01 | 272.308 | 242.956 to 248.373 |
| inv_public_lakh | 6 | 1957-07 | 24.582 | 19.223 to 19.223 |
| inv_total_lakh | 8 | 1957-01 | 389.785 | 347.73 to 356.759 |
| ksc_majority_risk | 1 | 1957-01 | 0.04 | 0.19 to 0.25325 |
| ledger_gov_net_lending_lakh | 6 | 1957-07 | -120.57 | -115.727 to -114.919 |
| ledger_rbk_reserves_lakh | 4 | 1957-09 | 6324.96 | 6133.8 to 6194.66 |
| leg_acts | 3 | 1957-03 | 12 | 0 to 11.55 |
| leg_acts_major | 1 | 1957-06 | 1 | 0 to 0.55 |
| leg_adjournment_notices | 3 | 1957-06 | 1 | 0 to 0 |
| leg_amendments_adopted | 1 | 1957-06 | 2 | 0 to 0 |
| leg_amendments_moved | 1 | 1957-06 | 9 | 0 to 3.3 |
| ... 22 more |  |  |  |  |

## 5. Menu outcomes whose fact is missing from effects.facts (0)

53 fact effects checked over 105 outcomes (0 without a menu file entry, e.g. templated) (A-NG6).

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
