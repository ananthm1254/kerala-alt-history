# Milestone 9.5 report: engine faults and calibration after 9D

Branch `exp/core-v3`. DEVIATIONS D-196 to D-212. Committed after the Treasury reconciliation (section 3.1) and the follow-up decisions (section 3.2). Backtest: `rust/kerala_econ/BACKTEST_1962_1975.md`.

## Summary

| Item | Brief | Result |
|---|---|---|
| 1. D-195 CES phase-in | `korea_hci` unlocks without crashing | **Done** (D-196) |
| 2. D-178 Food Zone | rest-of-world rice ceiling, food reserve floor, quota on; 1964-66 spike | **Done, with an open 1970s finding** (D-197, D-198, D-203) |
| 3. D-177/D-179 opening | firm loans, note share, reserve target, ownership | **Done**; ownership opt-in (Milestone 10). Monetisation no longer fires in 1962-71 (D-200, D-209) |
| 3.1 Treasury reconciliation | 1962 `gov_nl` within ±25 of v3 | **Done**: -222.1 against -246.0 (D-207 to D-210) |
| 3.2 Productivity trend, wage damper | mode-2 TFP drift; damper on wage indexation | **Done** (D-211, D-212); the damper barely binds |
| 4. Calibration | investment, crop prices, paddy rain, `monsoon_amp`, diagnostics | **Done**; `monsoon_amp` stays 0.5 (D-199, D-201, D-202, D-204 to D-206) |
| 5. Gate | tests, pymodule, backtest, parity, pytest, commit | See section 6 |

## 1. CES phase-in (D-196)

- `open_recipe` lists a non-importable good it opens in CES groups in `cfg.ces_phased`.
- `econ_prod::ces_phase` gives the good the CES share `0.9 x supply / group draw`, solved exactly through the CES
  normalisation. With no plant it has no weight.
- Its demand-led makers plan to the month's draw.
- `UnlockPath korea_hci` in month 13 (`milestone9_5.rs`): worst real GDP 0.999 of the free run, grids 0.998, thermal generating once its plant stands.
- The soak unlocks the whole path.

## 2. Food Zone (D-197, D-198, D-203)

**Built**
- `world.row_rice_cap_*`: v3's maritime ceiling on rest-of-world rice, opened by the home premium. The bridge sends
  `row.cap_share x econ_rs.row_rice_cap_scale` (1.5).
- `fx.food_reserve_floor_months` 1.0: food imports cannot take reserves below a month of imports.
- `econ_rs.india_quota.on` = 1.
- **Bridge fix (D-198).** The quota now carries India's central allotment as well as the private leg. At 9D the quota cut the
  engine's whole India leg by v3's private multiple (0.04 from 1965-11), so the engine lost the central rice too.

**1964-67 (mode 2, 1962 = 100)**

| | 1963 | 1964 | 1965 | 1966 | 1967 |
|---|---:|---:|---:|---:|---:|
| Real GDP a head | 97.9 | 92.7 | 92.8 | 95.4 | 93.4 |
| Rice price | 99 | 99 | 104 | 108 | 111 |
| Poverty | 0.395 | 0.425 | 0.448 | 0.460 | 0.445 |
| Cover (months) | 3.7 | 2.9 | 3.1 | 3.2 | 3.2 |

- Final run (with sections 3.1 and 3.2). Met: 1966-67 GDP at 95-97% of 1963 (target at least 80%), cover over 1.5, poverty up.
- Weak: the rice spike is +8% by 1966. Without the central-allotment fix it was +18%, but that run then collapsed in 1972-75.

**1970-75 (OPEN, D-203)**
- Real GDP a head falls to 86.8 in 1974 and 88.6 in 1975 (78 before sections 3.1-3.2), CPI 1.75 by 1975 (2.4 before), unemployment 28.7% (32%).
- The ablations below were run before sections 3.1-3.2.
- Ablations:
  - Border friction off: little change.
  - India quota off: 1975 GDP 7,011, CPI 1.49.
  - Rest-of-world ceiling off: the 9D collapse returns (cover 0 by 1970).
- The quota holds India rice near 0.9x its opening units from 1966 while population grows 17%. The engine answers a binding cap
  through the rice price and the wage-price loop rather than lower consumption.
- For the user:
  - (a) Engine: v3's own rice demand response on the Rust households.
  - (b) Canon: a larger central allotment path after 1966 (`rice.allotment` stays at 3.07 to 1975).

## 3. Opening balance sheet (D-200)

**Built**
- `opening.loans_by_cost`: v3's 3,675 lakh of firm loans open as working-capital loans by operating cost.
- Company `ebitda_ema` opens at cutover operating cash. Before, it opened at 0, so the month-1 DSCR test locked every indebted
  company's dividend.
- The import-correction search runs on the loan-free, domestically owned opening. The opening is then rebuilt with the corrections found.
- `[portfolio] share0`: households open at v3's note share (0.4275).
- `opening.res_target_at_open`: the RBK sterilises only new excess reserves.

| | v3 | Before | Now |
|---|---:|---:|---:|
| Opening bank government bonds | 4,870 | 14,072 | 5,749 |
| Treasury interest, 1962, standalone (a month) | 33-45 | ~90 | 64-66 |
| Month-1 real GDP | 6,323 | 6,147 | 6,097 |

**Ownership: opt-in (`export_econ_rs_cutover.py --ownership`)**
- The brief nets the opening repatriation (145 a month) against `ext.other_imports_lakh_pa`. In the engine that lever is the
  households' own purchases abroad (v3 `import|hh` and foreign services, 128 a month), not a payment by firms.
- With ownership on:
  - month-1 GDP is 5,994 (-5.2% of v3);
  - steady imports are 1,062 (v3 1,389);
  - exports are 967 (v3 1,094).
- That breaks `milestone7` and `milestone9a`, so ownership stays off until the netting is re-mapped (OPEN). The 8 pools' shares are written as comments.

**Mode-2 fiscal figures (1962), before section 3.1**
- `gov_nl` -192 a month (target -246 ± 50, 4 outside).
- `gov_interest` 63-69, of which about 25 is RBK-held bonds (returned as RBK profit) and 11 external.
- **`fiscal_monetisation` fired every year (FIXED in section 3.1, D-209).**
  - The flag trips when the central bank has funded over 25% of cumulative borrowing.
  - The banks take new bonds only up to their opening share (0.41) plus `finance.bond_appetite` (0.01) of deposits. That room is
    used up from month 10, and 60-80% of each later deficit goes to the RBK.
  - This is policy or calibration (`finance.bond_appetite`, small savings, external loans), not the flag.

### 3.1 Treasury reconciliation, 1962 (DONE: D-207 to D-210)

The user's decisions on the consultation (2026-12-05) were applied in order, rerunning the 1962 probe after each step.

| 1962, lakh a month | v3 | Rust before | Rust now | Fix |
|---|---:|---:|---:|---|
| Ration sales | 530.9 | 236.5 | 295.6 | D-208: issue price at cost (1.0, was 0.8) |
| Ration procurement (+ government imports in v3) | 521.2 | 291.1 | 291.3 | |
| **Ration, net** | **+9.7** | **-54.6** | **+4.3** | |
| Taxes and state companies' receipts | 450.2 | 487.4 | 450.8 | D-210: `econ_rs.align.corp` 0.706 -> 0.518 |
| Plan envelope (goods + capital) | 312.4 | 293.5 | 314.3 | D-210: `econ_rs.align.plan` 1.1 -> 1.172 |
| Plan goods (`gov_goods`) | 193.1 | 186.6 | 193.2 | |
| **Plan capital paid (`gov_works`)** | **119.3** | **26.9** | **97.8** | D-207: opening pipeline of Plan works |
| Public wages | 246.2 | 246.4 | 246.5 | |
| Transfers | 110.4 | 101.9 | 102.1 | |
| **Interest** | **33.0** | **65.3** | **51.7** | D-209: bonds 4.25%, RBK holdings 3.0% |
| RBK profit remitted | 0 | 1.8 | 12.3 | D-209: monthly, not each January |
| **Net lending** | **-246.0** | **-192.5** | **-222.1** | gap 23.9 (was 53.5) |

1. **Plan works pipeline (D-207).**
   - `construction.seed_plan_pipeline` is on in `kerala_full`. In the first month the Plan works open with one vintage a month over
     each archetype's build time, part done and part paid, like D-73's private pipeline.
   - Works are paid as they are built, so the cash outlay is 97.8: the envelope's capital part is 110, v3's 119.3.
2. **Ration (D-208).**
   - Root cause: the generated `kerala_full` lever `ration.issue_price` was 0.8, the starter fixture's standing 20% subsidy.
     The 1961 shops sold at cost, so the overlay sets 1.0.
   - The opening stock was not the cause: procurement is within 2% of sales at cost.
   - Rust's ration volume is still about 56% of v3's by value.
3. **Interest (D-209).**
   - Bonds pay the Bank Rate + 0.25 (4.25%) and the RBK's holdings are priced as ways-and-means at the Bank Rate - 1.0 (3.0%).
     `kerala_full`'s Bank Rate is 5%, a point above the real 4%, so the spreads are -0.0075 (`spread_bond`) and -0.02 (new
     `finance.wma_spread`).
   - The RBK remits 85% of its profit every month (new `finance.rbk_remit_monthly`).
   - **Added: deposits at the Bank Rate - 2.0 (`spread_dep` 0.02, was 0.015; ESTIMATE).**
     - With the lower coupon and the old deposit spread, the bond-heavy banks (whose reserves earn nothing) lost money once the
       Bank Rate rose in 1965.
     - federal_bank was recapitalised every year from 1966, and `bank_stress` fired every year of the backtest.
     - At 2.0 the lowest CAR rises from 0.065 (1962) to 0.17 (1971) and the flag never fires.
4. **Alignment and monetisation (D-209, D-210).**
   - `kerala_full` sets `monetise_warn` 0.65 and `bond_appetite` 0.04; the starter fixture keeps 0.25 and 0.01.
   - `fiscal_monetisation` now fires in no month of 1962-71 (every month before).

**Side effects found by the Rust suite.** The tests were adjusted; each change is in the test's overlay or follows a config flag.
- `gate_rigid_peg_stress`:
  - with the ration at cost the peg's reserves hold for all 180 months;
  - its overlay now keeps the old 0.8 subsidy explicitly, and the squeeze (month 145) and crisis (165) are as before.
- `test_wc_cap_forces_insolvency_of_a_loss_maker`:
  - the office's bank sits at its capital ceiling and lends only from its profit, and the lower coupon stopped the uncapped
    overdraft in month 4;
  - the test pins `spread_bond` 0 to test the cap alone.
- `test_ext_debt_aid_service_and_arrears`: the RBK remittance check follows `rbk_remit_monthly`.
- `incidence_5_bank_rate_up_300bp`:
  - capex now falls 1.0% (7.1% before); most of the 7.1% was bank capital eroded as deposit costs rose with the rate;
  - the test asserts a fall (before 9.5: a move under 10% either way), and the desired-expansion channel is asserted separately
    (D-201, revised in D-209).

### 3.2 Productivity trend and wage damper (D-211, D-212)

- **Baseline TFP in mode 2 (D-211).**
  - Dated levers: `econ_rs.tfp_drift_pa.agri` 0.7%, `.mfg` 1.2% and `.services` 0.8% a year.
  - They compound from the first mode-2 month, on top of diffusion's deviation in `ext_tfp_mult`. Modes 0 and 1 are unchanged.
- **Wage damper (D-212).**
  - `labour.u_index_damp_start` (0 = off; 0.18 in `kerala_full`), slope 3.0 and floor 0.25 on the CPI pass-through into wages.
  - **Finding: it barely binds.** The soak with it off differs by under 0.01%.
  - The 1999-2001 collapse is removed by the ration at cost (D-208): with the 0.8 subsidy the 1992-2001 decade still collapses
    (real GDP 7,011, CPI 5.16) with the damper on.

**Mode 2, 1962-71 (`tools/trace_mode2_10y.py`, final)**

| Year | Real GDP (1962 = 1) | CPI | Unemp | Cover (mo) | Poverty | gov_nl | Investment |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1962 | 1.000 | 0.968 | 11.2% | 5.1 | 0.421 | -222 | 664 |
| 1963 | 0.996 | 0.964 | 9.6% | 3.7 | 0.395 | -227 | 664 |
| 1964 | 0.956 | 0.979 | 11.7% | 2.9 | 0.425 | -215 | 677 |
| 1965 | 0.969 | 1.031 | 13.8% | 3.1 | 0.448 | -23 | 706 |
| 1966 | 1.009 | 1.083 | 15.5% | 3.2 | 0.460 | -112 | 786 |
| 1967 | 1.000 | 1.110 | 15.9% | 3.2 | 0.445 | -70 | 830 |
| 1968 | 1.082 | 1.134 | 16.7% | 3.7 | 0.441 | -121 | 906 |
| 1969 | 1.064 | 1.157 | 18.0% | 3.3 | 0.453 | -138 | 989 |
| 1970 | 1.110 | 1.170 | 17.8% | 3.4 | 0.428 | -168 | 1095 |
| 1971 | 1.181 | 1.188 | 18.4% | 3.0 | 0.418 | -167 | 1190 |

- Real GDP grows 18% over the decade (1964: -4.0%), but unemployment climbs from 11% to 18%: output grows and jobs do not keep pace.
- 1962-75 backtest:
  - GDP per head 88.6 in 1975 (78.0 before), CPI 1.754 (2.415), unemployment 28.7% (32.1%).
  - The licence squeeze fires from 1972. No monetisation or bank-stress flags.

## 4. Calibration (D-199, D-201, D-202, D-205)

**Investment (D-201)**
- `firms.max_monthly_invest` 0.05 (was 0.015), `invest_kappa` 0.0484.
- +300 bp on the Bank Rate: company capex -7.1% (was +3%), real GDP -0.3%, before section 3.1. With the 1961 spreads (D-209) the
  banks keep their margin and capex falls 1.0% (most of the 7.1% was bank capital eroded). `incidence_5` asserts both falls.

**Market-priced crops (D-199)**
- `cost_push_weight` 0.25 for rubber, pepper, tea, coffee, copra and paddy.
- A 30% rubber export duty: home price -2.9% (was -0.4%), tyre unit cost -1.2%, tyre exports +2.8%.
- Tyre output and margin stay flat, because the saving passes into the tyre price. `incidence_3` asserts the price and export moves.

**Paddy rain (D-202)**
- Traditional paddy's rain elasticity 0.50 (was 0.65). A 1964-type year now cuts the crop 4.9% against the 1901-60 mean.

**`monsoon_amp` 1.0 (D-205)**
- Test: 40 seeds x 120 months, all four channels.

| | 0.5 (default) | 1.0 |
|---|---:|---:|
| Mean real GDP gap, years 1-10 | -0.3% | -1.6% |
| Mean real GDP gap, year 10 | -1.0% | -2.5% |
| Mean CPI gap, years 1-10 | +1.4% | +1.7% |
| Annual GDP p90-p10, year 1 | 3.4% | 7.6% |
| Annual GDP p90-p10, year 10 | 3.5% | 6.6% |

- The year-1 spread at 1.0 is twice the 1.5-4% band, so the default stays 0.5.
- The cause is single-month rain ratios (dry months 0.01-3).
- Next step: weight each crop's rain by its season.

## 5. Diagnostics

**The ten-year stagnation (D-204, FIXED by D-211)**
- Before 9.5's section 3.2, mode 2 had no baseline productivity trend: `kerala_full` has no `[lever_drift]`, and the bridge's
  `ext_tfp` sent only diffusion's deviation from its reference path.
- With the Food Zone off, real GDP rose 13% over 1962-75 against population +17%.
- Now (section 3.2): real GDP +18% over 1962-71 with the Food Zone on.

**The 40-year soak, decade means (final; before section 3.1 in brackets)**

| Decade | Agriculture | Manufacturing | Services | Real GDP | CPI | Poverty | Cover |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1962-71 | 51.0% | 12.6% | 25.1% | 7,264 (7,243) | 1.04 (1.04) | 0.45 (0.44) | 14.7 (13.8) |
| 1972-81 | 44.2% | 17.2% | 22.5% | 10,906 (10,928) | 1.76 (1.75) | 0.42 (0.43) | 12.9 (11.4) |
| 1982-91 | 36.4% | 20.3% | 21.0% | 14,243 (14,296) | 2.16 (2.31) | 0.36 (0.38) | 9.0 (5.2) |
| 1992-2001 | 28.4% | 22.2% | 20.7% | 17,003 (10,350) | 2.17 (4.01) | 0.36 (0.54) | 6.3 (2.7) |

- **The 1999-2001 collapse is gone.** The cause was the ration's standing 20% subsidy (D-208), not the wage loop: the damper
  (D-212) barely binds.
- **Still open (D-206):**
  - Public debt rises from 47,096 (1981) to 132,016 (1991) and 207,087 (2001), with deficits of 1,900-2,450 a month. The soak
    sets no fiscal rule.
  - Reserves hold: 36,411 (1981), 32,077 (1991), 49,644 (2001).
  - Unemployment reaches 21% by 1991 and 35% by 2001.
  - Services' share falls from 25.1% to 20.7%.
- Classification: policy decisions (a fiscal rule, real exchange-rate policy) plus an engine finding on jobs (section 7).

## 6. Verification (2026-12-05, final)

- **Rust:** `cargo test --release --workspace` 111 passed, 0 failed, 55 ignored. That covers `gate_a_managed_fx`,
  `gate_rigid_peg_stress`, `milestone9d_incidence`, `milestone9d_ensemble`, `milestone9d_soak` and `milestone9_5`.
- **Python:** `pytest -q sim/tests/test_core_v3_econ_rs.py` 27 passed. These include:
  - `test_mode2_1962_gov_nl_parity_and_mode0_untouched`, with its tolerance unchanged;
  - mode 0 bit-identity.
- **PyO3:** the module was rebuilt and `target/pymodule` synced.
- **Shadow parity** (`tools/econ_rs_parity_report.py`, 24 months, gap rs/v3 - 1; before 9.5's section 3.1 in brackets):

  | Series | Gap now | Gap before |
  |---|---:|---:|
  | GDP | -3.1% | -2.1% |
  | CPI | -2.0% | +0.1% |
  | Poverty | -9.4% | -0.9% |
  | Cover | +83% | +79% |
  | Exports | -10.4% | -10.2% |
  | Imports | -5.4% | -6.6% |

  - The ration at cost lowers the CPI and poverty against v3; `rust/kerala_econ/PARITY_SHADOW.md` has the details.
- **Regenerated:** `BACKTEST_1962_1975.md`.
- **Tests changed:**
  - `milestone9d_soak.rs`: unlocks `korea_hci` whole.
  - `milestone9d_incidence.rs`:
    - rubber: the price falls and tyre exports rise;
    - Bank Rate: capex falls and desired expansion falls.
  - `milestone7.rs`: the peg stress keeps the 0.8 ration subsidy.
  - `milestone8_5.rs`: the cap test pins `spread_bond` 0.
  - `milestone9a.rs`: the remittance check follows `rbk_remit_monthly`.
- **Mode 0** is untouched. Every change is in:
  - the Rust engine, behind config flags off by default;
  - `kerala_full`'s config;
  - the exporter;
  - the mode-2 bridge path (`tfp_drift` returns 1.0 below mode 2);
  - `econ_rs.*` levers.

## 7. Open, for the user

1. **Food Zone 1970s (D-203).** It is much eased: GDP per head 88.6 in 1975, against 78. Output still falls in 1972-74 under the
   licence squeeze. The two routes are unchanged: the engine's rice demand response, or canon for the central allotment after 1966.
2. **Ownership netting (D-200).** Map repatriation to its own BoP line. Deferred to Milestone 10.
3. **What the Treasury still leaves:**
   - Plan works paid 97.8 against v3's 119.3 (works are paid as built);
   - the ration's volume, about 56% of v3's;
   - transfers, 102 against 110;
   - the tax mix: corporation tax still carries v3's residual indirect heads.
4. **Jobs.** Unemployment rises from 11% to 18% over 1962-71 while real GDP grows 18%, and reaches 35% by 2001 in the soak.
   This is the next engine question: labour absorption.
5. **Soak policy (D-206).** The soak still needs a fiscal rule (debt reaches 207,087 by 2001) and a real exchange-rate policy for
   40-year runs.
6. **Estimates to check.** The deposit spread (Bank Rate - 2.0, D-209) and the TFP drift rates (D-211) are estimates. Real 1961
   deposit rates would be a short Hydrogen check.
