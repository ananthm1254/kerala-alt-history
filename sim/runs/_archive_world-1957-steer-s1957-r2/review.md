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
| acc_trade_balance_lakh | 1956-12: -24.52 | 1957-01: -303.03 | 1136% | 50% |
| acc_current_account_lakh | 1956-12: 53.26 | 1957-01: -208.82 | 492% | 50% |
| acc_gov_net_lending_lakh | 1956-12: -21.84 | 1957-01: -87.72 | 302% | 50% |

## 3. Constant or empty indicator columns (of 214; 14 listed in flat_ok)

- empty all year: 0 []
- constant, but different from the previous December (annual-looking): 4 ['gov_adopted', 'actors_residual_min', 'hh_kappa', 'leg_ordinances_lapsed']
- constant and equal to the previous December (monthly and flat, Claude to sort): 42 ['gov_bills_in', 'gov_forks', 'foreign_leverage_india', 'nl_pepper_t_year', 'nl_cardamom_t_year', 'disasters_flood', 'disasters_landslides', 'agri_food_stress', 'health_epidemic_deaths', 'inr_per_krs', 'usd_per_krs', 'krs_par_usd_cents', 'rbk_reserves_inr_share', 'rbk_reserves_gbp_share', 'rbk_reserves_usd_share', 'rbk_fx_valuation_crore', 'xc_takeup', 'exch_crash', 'export_row_coconut_oil_lakh', 'export_row_copra_lakh', 'export_row_fish_lakh', 'export_row_coconut_other_lakh', 'dev_running_cost_lakh', 'power_supply_mw', 'power_factor', 'dev_cdr_cut_per_1000', 'dev_external_secured_lakh', 'dev_reimbursed_lakh', 'dev_plant_strikes', 'inv_public_lakh', 'org_campaigns', 'hh_check_1', 'hh_check_2', 'hh_check_3', 'identity_fired', 'mov_tamil_taluk_demand', 'mov_canara_demand', 'boom_gap', 'bust_distress', 'charisma_cpk', 'leg_adjournment_admitted', 'acc_bop_residual_lakh']

## 4. Indicators outside the kickoff 5th to 95th band (0 columns)

no kickoff ensemble for 1957 beside the run.

None.

## 5. Menu outcomes whose fact is missing from effects.facts (0)

46 fact effects checked over 98 outcomes (0 without a menu file entry, e.g. templated) (A-NG6).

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
