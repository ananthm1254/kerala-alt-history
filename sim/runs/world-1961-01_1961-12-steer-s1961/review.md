# Review findings: world-1961-01_1961-12-steer-s1961

Mechanical findings only (framework review T6). Claude reads them and does the judgement items; nothing here decides.

## 1. Names of the dead in later events (0)

None.

## 2. December to January level jumps (12)

Against world-1960-01_1960-12-steer-s1960 1960-12 against 1961-01. Limits: `jump` rule in params/checks.yaml.

| column | from | to | change | limit |
|---|---|---|---|---|
| rain_pct_normal | 1960-12: 49 | 1961-01: 82 | 67% | 50% |
| rice_stock_months | 1960-12: 2.54 | 1961-01: 3.93 | 55% | 50% |
| rice_imports_t | 1960-12: 23431 | 1961-01: 60000 | 156% | 50% |
| rice_open_market_premium | 1960-12: 0.012 | 1961-01: 0.029 | 142% | 50% |
| ration_subsidy_lakh | 1960-12: 97.2265 | 1961-01: 0 | 100% | 50% |
| fp_births_averted | 1960-12: 27325 | 1961-01: 43670 | 60% | 50% |
| firms_spend_lakh | 1960-12: 18.4166 | 1961-01: 7.9166 | 57% | 50% |
| firms_light_entries | 1960-12: 15 | 1961-01: 26 | 73% | 50% |
| dev_account_industry_jv_lakh | 1960-12: 36 | 1961-01: 13 | 64% | 50% |
| hh_deprivation_max | 1960-12: 0.0166 | 1961-01: 0.0365 | 120% | 50% |
| leg_acts | 1960-12: 1 | 1961-01: 0 | 100% | 50% |
| acc_current_account_lakh | 1960-12: -278.08 | 1961-01: -425.41 | 53% | 50% |

## 3. Constant or empty indicator columns (of 256; 14 listed in flat_ok)

- empty all year: 0 []
- constant, but different from the previous December (annual-looking): 28 ['ration_subsidy_lakh', 'fp_clinics', 'fp_acceptors', 'fp_births_averted', 'fp_sterilised_stock', 'cotton_imports_t', 'cotton_cost_lakh', 'payroll_da_pct', 'actors_residual_min', 'mov_tamil_taluk_demand', 'mov_canara_sup', 'mov_canara_demand', 'lb_bodies_panchayat', 'lb_bodies_municipality', 'lb_bodies_corporation', 'lb_pop_town_m', 'lb_pop_city_m', 'lb_adults_m', 'election_held', 'seats_kerala_state_congress', 'seats_communist_party', 'seats_community_lists', 'seats_loyalist', 'seats_muslim_league', 'seats_independents', 'seats_ttnc', 'seats_kannada_janata_vedike', 'seats_kerala_socialist_party']
- constant and equal to the previous December (monthly and flat, Claude to sort): 38 ['acts_bodies', 'acts_waiting_builds', 'gov_forks', 'w1e_acres_sold', 'w1e_proceeds_lakh', 'pfc_drawn_lakh', 'disasters_landslides', 'agri_food_stress', 'ration_margin_lakh', 'inr_per_krs', 'usd_per_krs', 'krs_par_usd_cents', 'rbk_reserves_inr_share', 'rbk_reserves_gbp_share', 'rbk_reserves_usd_share', 'rbk_fx_valuation_crore', 'xc_takeup', 'exch_futures_oi_t', 'exch_crash', 'export_row_coconut_oil_lakh', 'export_row_copra_lakh', 'export_row_fish_lakh', 'export_row_coconut_other_lakh', 'power_factor', 'dev_cdr_cut_per_1000', 'dev_external_secured_lakh', 'dev_reimbursed_lakh', 'cap_roads', 'org_campaigns', 'hh_check_1', 'hh_check_2', 'hh_check_3', 'hh_kappa', 'identity_fired', 'boom_gap', 'charisma_cpk', 'leg_ordinances_lapsed', 'acc_bop_residual_lakh']

## 4. Indicators outside the kickoff 5th to 95th band (19 columns)

kickoff-1961-s1961: 30 seeds, 5th to 95th percentile by month.

| column | months_outside | first | value | band |
|---|---|---|---|---|
| acc_current_account_lakh | 1 | 1961-11 | 19.37 | 19.8245 to 25.781 |
| acc_hh_balance_lakh | 1 | 1961-07 | 100.71 | 101.995 to 102.338 |
| actors_named_workers | 1 | 1961-08 | 13744.5 | 13834.7 to 17293.2 |
| dev_plant_strikes | 1 | 1961-06 | 1 | 0 to 0.55 |
| exch_cap_lakh | 1 | 1961-03 | 6719.2 | 6789.44 to 8169.92 |
| exch_index | 2 | 1961-02 | 210.38 | 212.756 to 243.475 |
| firms_light_entries | 2 | 1961-01 | 26 | 12 to 19 |
| hh_deprivation_max | 5 | 1961-08 | 0.0404 | 0.039245 to 0.04012 |
| hh_deprivation_wl | 4 | 1961-09 | 0.00592 | 0.0056745 to 0.0058375 |
| hh_deprived_k | 1 | 1961-08 | 2344.52 | 2325.27 to 2331.63 |
| hh_deprived_pct | 1 | 1961-08 | 10.314 | 10.2294 to 10.258 |
| hh_money_drift_lakh | 1 | 1961-05 | 98.973 | 81.306 to 98.1585 |
| hh_saving_lakh | 1 | 1961-07 | 99.518 | 100.249 to 101.24 |
| leg_acts_major | 2 | 1961-03 | 1 | 0 to 0 |
| leg_adjournment_admitted | 1 | 1961-07 | 1 | 0 to 0.55 |
| leg_amendments_adopted | 1 | 1961-11 | 8 | 1 to 4.55 |
| leg_amendments_moved | 1 | 1961-11 | 41 | 6 to 25.75 |
| leg_pmb_introduced | 1 | 1961-11 | 3 | 0 to 2.55 |
| politics_growth_per_head | 1 | 1961-12 | -0.006 | -0.00671 to -0.0061 |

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
| exports_row_crore | Exports to the rest of the world | 65.578 | [45.0, 61.0] | above |
