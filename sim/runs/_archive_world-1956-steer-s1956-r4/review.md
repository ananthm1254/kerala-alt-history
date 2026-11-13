# Review findings: world-1956-01_1956-12-steer-s1956

Mechanical findings only (framework review T6). Claude reads them and does the judgement items; nothing here decides.

## 1. Names of the dead in later events (0)

None.

## 2. December to January level jumps (18)

Against world-1955-01_1955-12-steer-s1955 1955-12 against 1956-01. Limits: `jump` rule in params/checks.yaml.

| column | from | to | change | limit |
|---|---|---|---|---|
| rain_mm | 1955-12: 19.8 | 1956-01: 7.9 | 60% | 50% |
| rice_stock_months | 1955-12: 2.39 | 1956-01: 4.02 | 68% | 50% |
| ration_margin_lakh | 1955-12: 29.0442 | 1956-01: 0 | 100% | 50% |
| health_epidemic_deaths | 1955-12: 76.5 | 1956-01: 7.1 | 91% | 50% |
| cpi_yoy | 1955-12: 0.005 | 1956-01: 0.015 | 200% | 50% |
| firms_spend_lakh | 1955-12: 0.8333 | 1956-01: 5.75 | 590% | 50% |
| dev_account_industry_jv_lakh | 1955-12: -115.8 | 1956-01: -25.2 | 78% | 50% |
| hh_deprivation_max | 1955-12: 0.0424 | 1956-01: 0.0674 | 59% | 50% |
| leg_sittings | 1955-12: 4 | 1956-01: 0 | 100% | 50% |
| leg_acts | 1955-12: 8 | 1956-01: 0 | 100% | 50% |
| leg_adjournment_notices | 1955-12: 1 | 1956-01: 0 | 100% | 50% |
| leg_questions_notices | 1955-12: 280 | 1956-01: 0 | 100% | 50% |
| leg_questions_oral | 1955-12: 41 | 1956-01: 0 | 100% | 50% |
| leg_calling_attention | 1955-12: 4 | 1956-01: 0 | 100% | 50% |
| leg_disorder | 1955-12: 1 | 1956-01: 0 | 100% | 50% |
| leg_pmb_introduced | 1955-12: 1 | 1956-01: 0 | 100% | 50% |
| leg_resolutions | 1955-12: 1 | 1956-01: 0 | 100% | 50% |
| ledger_gov_net_lending_lakh | 1955-12: -18.63 | 1956-01: -3.57 | 81% | 50% |

## 3. Constant or empty indicator columns (of 217; 14 listed in flat_ok)

- empty all year: 0 []
- constant, but different from the previous December (annual-looking): 15 ['exch_listings', 'mov_tamil_taluk_demand', 'mov_canara_sup', 'mov_canara_demand', 'election_held', 'seats_kerala_state_congress', 'seats_communist_party', 'seats_community_lists', 'seats_loyalist', 'seats_muslim_league', 'seats_independents', 'seats_ttnc', 'seats_kannada_janata_vedike', 'acc_bop_residual_lakh', 'xc_takeup']
- constant and equal to the previous December (monthly and flat, Claude to sort): 37 ['gov_acts_passed', 'gov_forks', 'foreign_leverage_india', 'disasters_flood', 'disasters_landslides', 'agri_food_stress', 'inr_per_krs', 'usd_per_krs', 'krs_par_usd_cents', 'rbk_reserves_inr_share', 'rbk_reserves_gbp_share', 'rbk_reserves_usd_share', 'rbk_fx_valuation_crore', 'firms_entries', 'exch_crash', 'export_row_coconut_oil_lakh', 'export_row_copra_lakh', 'export_row_fish_lakh', 'export_row_coconut_other_lakh', 'power_supply_mw', 'power_factor', 'dev_cdr_cut_per_1000', 'dev_external_secured_lakh', 'dev_reimbursed_lakh', 'dev_plant_strikes', 'org_campaigns', 'actors_named_workers', 'actors_residual_min', 'hh_check_1', 'hh_check_2', 'hh_check_3', 'identity_fired', 'boom_gap', 'bust_distress', 'charisma_cpk', 'leg_adjournment_admitted', 'leg_suspensions']

## 4. Indicators outside the kickoff 5th to 95th band (19 columns)

kickoff-1956-s1956: 30 seeds, 5th to 95th percentile by month.

| column | months_outside | first | value | band |
|---|---|---|---|---|
| acc_current_account_lakh | 2 | 1956-11 | 49.29 | 184.937 to 192.962 |
| acc_gov_net_lending_lakh | 1 | 1956-12 | -21.84 | -25.2355 to -22.0535 |
| acc_trade_balance_lakh | 2 | 1956-11 | -36.39 | 99.2625 to 107.286 |
| fund_release_lakh | 1 | 1956-12 | 1.72 | 2.25 to 2.25 |
| intention_ksc | 3 | 1956-10 | 0.281 | 0.33755 to 0.44955 |
| ledger_gov_net_lending_lakh | 1 | 1956-12 | -21.84 | -25.2355 to -22.0535 |
| ledger_rbk_reserves_lakh | 2 | 1956-11 | 5681.8 | 5796.09 to 5845.34 |
| leg_acts | 1 | 1956-08 | 12 | 3 to 10 |
| leg_bills_introduced | 2 | 1956-02 | 2 | 2.45 to 11 |
| leg_bills_passed_assembly | 1 | 1956-08 | 15 | 1 to 12.1 |
| leg_calling_attention | 1 | 1956-02 | 1 | 3 to 13 |
| leg_divisions | 1 | 1956-02 | 3 | 3.45 to 14.1 |
| leg_ordinances_lapsed | 1 | 1956-12 | 2 | 0 to 0 |
| leg_questions_notices | 1 | 1956-02 | 365 | 801.05 to 1298.95 |
| leg_questions_oral | 1 | 1956-02 | 44 | 82.7 to 161.55 |
| leg_resolutions | 1 | 1956-02 | 0 | 1 to 1 |
| leg_sittings | 1 | 1956-02 | 6 | 11.45 to 18 |
| news_active | 1 | 1956-05 | 8 | 2 to 6.55 |
| rbk_cover_months | 2 | 1956-11 | 6.937 | 7.04646 to 7.17718 |

## 5. Menu outcomes whose fact is missing from effects.facts (0)

46 fact effects checked over 98 outcomes (0 without a menu file entry, e.g. templated) (A-NG6).

None.

## 6. Fallbacks that fired

Not built: waits for R4 (fallback log).

## 7. Hidden items in public records

Not built: waits for X7.

## 8. Coupling counts

Not built: waits for X2 (`world check --coupling` exists separately).
